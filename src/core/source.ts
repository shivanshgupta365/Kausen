import path from "node:path";
import ts from "typescript";
import type { Snapshot } from "./git.js";

export interface SourceRef {
  repoId: string;
  path: string;
  line: number;
  commitSha: string;
}

export interface ExportedName {
  name: string;
  sourceRef: SourceRef;
}

export interface ImportedName {
  name: string;
  line: number;
}

export interface ModuleImport {
  kind: "static" | "reexport" | "dynamic" | "commonjs";
  from: string;
  specifier: string;
  importedNames: ImportedName[];
  to: string | null;
  status: "direct" | "unknown";
  reason?: string;
  sourceRef: SourceRef;
}

export interface ModuleInfo {
  path: string;
  exports: ExportedName[];
}

export interface ModuleMap {
  schemaVersion: 1;
  snapshot: { repoId: string; commitSha: string };
  modules: ModuleInfo[];
  imports: ModuleImport[];
  warnings: string[];
}

function lineOf(file: ts.SourceFile, node: ts.Node): number {
  return file.getLineAndCharacterOfPosition(node.getStart(file)).line + 1;
}

function isExported(node: ts.Node): boolean {
  return ts.canHaveModifiers(node) && Boolean(ts.getModifiers(node)?.some((m) => m.kind === ts.SyntaxKind.ExportKeyword));
}

function scriptKind(filePath: string): ts.ScriptKind {
  if (/\.tsx$/i.test(filePath)) return ts.ScriptKind.TSX;
  if (/\.jsx$/i.test(filePath)) return ts.ScriptKind.JSX;
  if (/\.[cm]?js$/i.test(filePath)) return ts.ScriptKind.JS;
  return ts.ScriptKind.TS;
}

function resolveTarget(target: string, paths: Set<string>): string | null {
  if (target.startsWith("../") || target === "..") return null;
  const roots = [target];
  if (/\.js$/i.test(target)) roots.push(target.slice(0, -3));
  if (/\.jsx$/i.test(target)) roots.push(target.slice(0, -4));
  if (/\.mjs$/i.test(target) || /\.cjs$/i.test(target)) roots.push(target.slice(0, -4));
  for (const root of roots) {
    const candidates = [
      root,
      ...[".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs"].map((ext) => root + ext),
      ...[".ts", ".tsx", ".js", ".jsx"].map((ext) => `${root}/index${ext}`),
    ];
    const match = candidates.find((candidate) => paths.has(candidate));
    if (match) return match;
  }
  return null;
}

function resolveImport(from: string, specifier: string, paths: Set<string>, configs: Map<string, string>,
  parsedConfigs: Map<string, ReturnType<typeof ts.parseConfigFileTextToJson>>, warnings: string[]): string | null {
  if (specifier.startsWith("./") || specifier.startsWith("../")) {
    return resolveTarget(path.posix.normalize(path.posix.join(path.posix.dirname(from), specifier)), paths);
  }
  const directory = path.posix.dirname(from);
  const configPath = [...configs.keys()]
    .filter((candidate) => directory === path.posix.dirname(candidate) || directory.startsWith(`${path.posix.dirname(candidate)}/`) || path.posix.dirname(candidate) === ".")
    .sort((a, b) => b.length - a.length)[0];
  if (!configPath) return null;
  let parsed = parsedConfigs.get(configPath);
  if (!parsed) {
    parsed = ts.parseConfigFileTextToJson(configPath, configs.get(configPath)!);
    parsedConfigs.set(configPath, parsed);
  }
  if (parsed.error || !parsed.config || typeof parsed.config !== "object") {
    warnings.push(`Could not parse project config ${configPath}; aliases remain unknown`);
    return null;
  }
  const config = parsed.config as { extends?: unknown; compilerOptions?: { baseUrl?: unknown; paths?: unknown } };
  const configuredPaths = config.compilerOptions?.paths;
  if (!configuredPaths || typeof configuredPaths !== "object" || Array.isArray(configuredPaths)) {
    if (config.extends) warnings.push(`Inherited aliases in ${configPath} are not expanded`);
    return null;
  }
  const base = path.posix.normalize(path.posix.join(path.posix.dirname(configPath),
    typeof config.compilerOptions?.baseUrl === "string" ? config.compilerOptions.baseUrl : "."));
  const matches = new Set<string>();
  for (const [alias, targets] of Object.entries(configuredPaths)) {
    if (!Array.isArray(targets) || alias.split("*").length > 2) continue;
    const star = alias.indexOf("*");
    const captured = star < 0 ? (specifier === alias ? "" : null) :
      specifier.startsWith(alias.slice(0, star)) && specifier.endsWith(alias.slice(star + 1))
        ? specifier.slice(star, specifier.length - (alias.length - star - 1)) : null;
    if (captured === null) continue;
    for (const target of targets) {
      if (typeof target !== "string" || target.split("*").length > 2) continue;
      const mapped = path.posix.normalize(path.posix.join(base, target.replace("*", captured)));
      const resolved = resolveTarget(mapped, paths);
      if (resolved) matches.add(resolved);
    }
  }
  if (matches.size > 1) warnings.push(`Ambiguous alias ${specifier} in ${from}`);
  if (!matches.size && config.extends) warnings.push(`Inherited aliases in ${configPath} are not expanded`);
  return matches.size === 1 ? [...matches][0] : null;
}

export function buildModuleMap(snapshot: Snapshot): ModuleMap {
  const modules: ModuleInfo[] = [];
  const imports: ModuleImport[] = [];
  const warnings: string[] = [];
  const paths = new Set(snapshot.files.keys());
  const configs = snapshot.configFiles ?? new Map<string, string>();
  const parsedConfigs = new Map<string, ReturnType<typeof ts.parseConfigFileTextToJson>>();
  for (const [filePath, content] of snapshot.files) {
    const file = ts.createSourceFile(filePath, content, ts.ScriptTarget.Latest, true, scriptKind(filePath));
    const exports: ExportedName[] = [];
    const sourceRef = (line: number): SourceRef => ({ repoId: snapshot.repoId, path: filePath, line, commitSha: snapshot.commitSha });
    const addImport = (kind: ModuleImport["kind"], specifier: string, importedNames: ImportedName[], line: number): void => {
      const to = resolveImport(filePath, specifier, paths, configs, parsedConfigs, warnings);
      imports.push({
        kind,
        from: filePath,
        specifier,
        importedNames,
        to,
        status: to ? "direct" : "unknown",
        ...(to ? {} : { reason: "External package, unsupported alias, or unresolved path" }),
        sourceRef: sourceRef(line),
      });
    };
    for (const node of file.statements) {
      if (ts.isExportAssignment(node) && !node.isExportEquals) {
        exports.push({ name: "default", sourceRef: sourceRef(lineOf(file, node)) });
      }
      if (ts.isImportDeclaration(node) && ts.isStringLiteral(node.moduleSpecifier)) {
        const specifier = node.moduleSpecifier.text;
        const importedNames: ImportedName[] = [];
        const bindings = node.importClause?.namedBindings;
        if (bindings && ts.isNamedImports(bindings)) {
          for (const element of bindings.elements) {
            importedNames.push({ name: (element.propertyName ?? element.name).text, line: lineOf(file, element) });
          }
        }
        addImport("static", specifier, importedNames, lineOf(file, node));
      }
      if (ts.isExportDeclaration(node)) {
        if (!node.moduleSpecifier && node.exportClause && ts.isNamedExports(node.exportClause)) {
          for (const element of node.exportClause.elements) {
            exports.push({ name: element.name.text, sourceRef: sourceRef(lineOf(file, element)) });
          }
        } else if (node.moduleSpecifier && ts.isStringLiteral(node.moduleSpecifier)) {
          const importedNames = node.exportClause && ts.isNamedExports(node.exportClause)
            ? node.exportClause.elements.map((element) => ({ name: (element.propertyName ?? element.name).text, line: lineOf(file, element) }))
            : [];
          addImport("reexport", node.moduleSpecifier.text, importedNames, lineOf(file, node));
          warnings.push(`Re-exported symbols are not expanded in ${filePath}`);
        }
      }
      const collectNestedImports = (child: ts.Node): void => {
        if (ts.isCallExpression(child) && child.expression.kind === ts.SyntaxKind.ImportKeyword) {
          const argument = child.arguments[0];
          const specifier = argument && ts.isStringLiteralLike(argument) ? argument.text : "<dynamic>";
          addImport("dynamic", specifier, [], lineOf(file, child));
        } else if (ts.isCallExpression(child) && ts.isIdentifier(child.expression) && child.expression.text === "require") {
          const argument = child.arguments[0];
          const specifier = argument && ts.isStringLiteralLike(argument) ? argument.text : "<non-literal require>";
          addImport("commonjs", specifier, [], lineOf(file, child));
        } else if (ts.isImportEqualsDeclaration(child) && ts.isExternalModuleReference(child.moduleReference)) {
          const expression = child.moduleReference.expression;
          const specifier = expression && ts.isStringLiteral(expression) ? expression.text : "<non-literal require>";
          addImport("commonjs", specifier, [], lineOf(file, child));
        }
        ts.forEachChild(child, collectNestedImports);
      };
      collectNestedImports(node);
      if (!isExported(node)) continue;
      const modifiers = ts.canHaveModifiers(node) ? ts.getModifiers(node) : undefined;
      const defaultExport = modifiers?.some((modifier) => modifier.kind === ts.SyntaxKind.DefaultKeyword) ?? false;
      if (ts.isVariableStatement(node)) {
        for (const declaration of node.declarationList.declarations) {
          if (ts.isIdentifier(declaration.name)) {
            exports.push({ name: declaration.name.text, sourceRef: sourceRef(lineOf(file, declaration)) });
          }
        }
      } else if (
        (ts.isFunctionDeclaration(node) || ts.isClassDeclaration(node) || ts.isInterfaceDeclaration(node) ||
          ts.isTypeAliasDeclaration(node) || ts.isEnumDeclaration(node)) && node.name
      ) {
        exports.push({ name: defaultExport ? "default" : node.name.text, sourceRef: sourceRef(lineOf(file, node)) });
      }
    }
    modules.push({ path: filePath, exports });
    const diagnostics = (file as ts.SourceFile & { parseDiagnostics?: readonly ts.Diagnostic[] }).parseDiagnostics ?? [];
    if (diagnostics.length > 0) warnings.push(`Parser recovered from syntax errors in ${filePath}`);
  }
  modules.sort((a, b) => a.path.localeCompare(b.path));
  imports.sort((a, b) => a.from.localeCompare(b.from) || a.sourceRef.line - b.sourceRef.line);
  return {
    schemaVersion: 1,
    snapshot: { repoId: snapshot.repoId, commitSha: snapshot.commitSha },
    modules,
    imports,
    warnings: [...new Set(warnings)],
  };
}
