import { createHash } from "node:crypto";
import ts from "typescript";
import type { Snapshot } from "../core/git.js";
import type { SourceRef } from "../core/source.js";

export type LifecycleRule = "success_after_caught_failure" | "unawaited_durable_write" | "state_before_delivery" | "blocking_write_before_dispatch";

export interface LifecycleCandidate {
  id: string;
  rule: LifecycleRule;
  status: "candidate";
  title: string;
  sourceRefs: [SourceRef, SourceRef];
  explanation: string;
  limitation: string;
}

const DURABLE = /^(?:flushStoreSaves|saveStoreToPg|persist\w*|commit\w*|saveSchedule\w*)$/i;
const DELIVERY = /^(?:send\w*|dial\w*|dispatch\w*|place\w*Call|trigger\w*Call)$/i;

function callName(node: ts.Node): string | null {
  if (!ts.isCallExpression(node)) return null;
  const expression = node.expression;
  return ts.isIdentifier(expression) ? expression.text : ts.isPropertyAccessExpression(expression) ? expression.name.text : null;
}

function descendants(node: ts.Node, predicate: (item: ts.Node) => boolean): ts.Node[] {
  const result: ts.Node[] = [];
  const visit = (item: ts.Node): void => {
    if (predicate(item)) result.push(item);
    ts.forEachChild(item, visit);
  };
  visit(node);
  return result;
}

function returnsSuccess(node: ts.Node): boolean {
  return descendants(node, (item) => ts.isPropertyAssignment(item) &&
    (ts.isIdentifier(item.name) || ts.isStringLiteral(item.name)) && item.name.text === "ok" &&
    item.initializer.kind === ts.SyntaxKind.TrueKeyword).length > 0;
}

/** Syntactic review prompts only. No interprocedural control-flow or runtime proof. */
export function inspectLifecycle(snapshot: Snapshot, changed: Set<string>): LifecycleCandidate[] {
  const candidates: LifecycleCandidate[] = [];
  for (const filePath of [...changed].sort()) {
    const content = snapshot.files.get(filePath);
    if (!content) continue;
    const file = ts.createSourceFile(filePath, content, ts.ScriptTarget.Latest, true,
      /\.tsx?$/i.test(filePath) ? ts.ScriptKind.TS : ts.ScriptKind.JS);
    const ref = (node: ts.Node): SourceRef => ({ repoId: snapshot.repoId, path: filePath,
      line: file.getLineAndCharacterOfPosition(node.getStart(file)).line + 1, commitSha: snapshot.commitSha });
    const add = (rule: LifecycleRule, first: ts.Node, second: ts.Node, title: string, explanation: string): void => {
      const sourceRefs: [SourceRef, SourceRef] = [ref(first), ref(second)];
      const id = `lifecycle_${createHash("sha256").update(`${snapshot.commitSha}:${filePath}:${rule}:${sourceRefs[0].line}:${sourceRefs[1].line}`).digest("hex").slice(0, 16)}`;
      candidates.push({ id, rule, status: "candidate", title, sourceRefs, explanation,
        limitation: "Syntactic review prompt only. Helper behavior, async completion, control-flow reachability, schedule state and runtime outcomes were not verified." });
    };
    const visit = (node: ts.Node): void => {
      if (ts.isTryStatement(node) && node.catchClause) {
        const awaited = descendants(node.tryBlock, ts.isAwaitExpression)[0];
        const success = descendants(node.catchClause.block, ts.isReturnStatement).find(returnsSuccess);
        if (awaited && success) add("success_after_caught_failure", awaited, success,
          "Failure path returns success after an awaited operation",
          "An awaited operation in a try block can fail, while its catch block contains an ok:true return. Check whether this hides a scheduler or persistence failure.");
      }
      if (ts.isBlock(node)) {
        const statements = node.statements;
        for (let index = 0; index < statements.length; index++) {
          const first = statements[index];
          if (ts.isExpressionStatement(first) && ts.isCallExpression(first.expression) && DURABLE.test(callName(first.expression) ?? "")) {
            const success = statements.slice(index + 1).find((item) => ts.isReturnStatement(item) && returnsSuccess(item));
            if (success) add("unawaited_durable_write", first, success,
              "Success can be returned before a durable write settles",
              "A write-like call is not awaited before an ok:true return. Check whether callers see success before commit.");
          }
          const text = first.getText(file);
          const marked = ts.isExpressionStatement(first) && /(?:remindedAt|deliveredAt|\bstatus\b)\s*=/.test(text) && /(?:remindedAt|deliveredAt|["'`]delivered["'`])/.test(text);
          if (marked) {
            const later = statements.slice(index + 1).find((item) => descendants(item, (child) => ts.isAwaitExpression(child) &&
              descendants(child, (nested) => ts.isCallExpression(nested) && DELIVERY.test(callName(nested) ?? "")).length > 0).length > 0);
            if (later) add("state_before_delivery", first, later,
              "Delivery state is marked before the delivery call settles",
              "A reminder/delivery state assignment precedes an awaited send or dial operation. Check what happens when that operation fails.");
          }
          const flush = descendants(first, (item) => ts.isAwaitExpression(item) &&
            descendants(item, (child) => ts.isCallExpression(child) && DURABLE.test(callName(child) ?? "")).length > 0).length > 0;
          if (flush) {
            const later = statements.slice(index + 1).find((item) => descendants(item, (child) =>
              ts.isCallExpression(child) && DELIVERY.test(callName(child) ?? "")).length > 0);
            if (later) add("blocking_write_before_dispatch", first, later,
              "Durable write may delay time-sensitive dispatch",
              "A write-like await precedes a dispatch call. Check the call deadline, timeout and failure reporting when persistence is slow.");
          }
        }
      }
      ts.forEachChild(node, visit);
    };
    visit(file);
  }
  return candidates;
}
