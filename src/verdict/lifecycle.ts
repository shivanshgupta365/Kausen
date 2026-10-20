import { createHash } from "node:crypto";
import ts from "typescript";
import type { Snapshot } from "../core/git.js";
import type { SourceRef } from "../core/source.js";

export type LifecycleRule = "success_after_caught_failure" | "unawaited_durable_write" | "state_before_delivery" | "blocking_write_before_dispatch" | "session_live_before_connection" | "schedule_admission_race" | "ambiguous_call_outcome" | "stale_live_filter" | "default_schedule_activation" | "schedule_write_without_admission";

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
const PREPARATION = /^(?:mint\w*(?:Token|Session)|create\w*Token)$/i;
const MARK_DELIVERED = /^(?:mark\w*(?:Reminded|Delivered)|record\w*Delivered)$/i;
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
      if (candidates.some(candidate => candidate.id === id)) return;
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
          const marked = (ts.isExpressionStatement(first) && /(?:remindedAt|deliveredAt|\bstatus\b)\s*=/.test(text) && /(?:remindedAt|deliveredAt|["'`]delivered["'`])/.test(text)) ||
            descendants(first, item => ts.isCallExpression(item) && MARK_DELIVERED.test(callName(item) ?? "")).length > 0;
          if (marked) {
            const later = statements.slice(index + 1).find((item) => descendants(item, (child) => ts.isAwaitExpression(child) &&
              descendants(child, (nested) => ts.isCallExpression(nested) && (DELIVERY.test(callName(nested) ?? "") || PREPARATION.test(callName(nested) ?? ""))).length > 0).length > 0);
            if (later) add("state_before_delivery", first, later,
              "Delivery state is marked before the delivery call settles",
              "A reminder/delivery state assignment precedes an awaited send or dial operation. Check what happens when that operation fails.");
          }
          const preparation = descendants(first, item => ts.isCallExpression(item) && PREPARATION.test(callName(item) ?? "")).length > 0;
          if (preparation) {
            const live = statements.slice(index + 1).find(item => descendants(item, child => ts.isCallExpression(child) &&
              /^(?:logCall|recordSession)$/.test(callName(child) ?? "") && /status:\s*["']in_progress["']/.test(child.getText(file))).length > 0);
            if (live) add("session_live_before_connection", first, live,
              "Token preparation is followed by a live-session claim",
              "Token/session preparation and an in_progress log occur in one block. Verify that an actual connection event, rather than token creation, gates this state.");
          }
          const capacityCheck = descendants(first, item => ts.isCallExpression(item) && /^(?:scheduleFitsCapacity|checkCapacity|isSlotAvailable)$/.test(callName(item) ?? "")).length > 0;
          if (capacityCheck && !/pg_advisory|for update|transaction|\.begin\(/i.test(node.getText(file))) {
            const write = statements.slice(index + 1).find(item => descendants(item, child => ts.isCallExpression(child) &&
              /^(?:mutateStore|saveSchedule|saveStoreToPg)$/.test(callName(child) ?? "")).length > 0);
            if (write) add("schedule_admission_race", first, write,
              "Capacity check and schedule write are separate operations",
              "A capacity check precedes a write without a visible transaction/lock in the block. Concurrent requests may both pass; helper transaction semantics need verification.");
          }
          if (ts.isIfStatement(first) && /status\s*!==?\s*["']missed["']/.test(first.expression.getText(file)) &&
              /return\s+\w+\.status/.test(first.thenStatement.getText(file))) add("ambiguous_call_outcome", first, first.thenStatement,
            "Raw failure statuses bypass outcome classification",
            "Only missed records enter classification; failed or unknown records return their raw status. Check placement and provider evidence before presenting a reason.");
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
      if ((ts.isFunctionDeclaration(node) || ts.isArrowFunction(node) || ts.isFunctionExpression(node)) && node.body) {
        const body = node.body;
        const bodyText = body.getText(file);
        const callFilters = descendants(body, child => ts.isCallExpression(child) && ts.isPropertyAccessExpression(child.expression) &&
          child.expression.name.text === "filter" && /calls$/i.test(child.expression.expression.getText(file)) &&
          /isActive\(|activeStates|in_progress/.test(child.getText(file)));
        if (callFilters.length && !/lastHeartbeat|last_heartbeat|isFresh|freshness|stale|browserSessionPresentation/.test(bodyText))
          add("stale_live_filter", callFilters[0], callFilters[0], "Live call filter has no visible freshness evidence",
            "An active-status filter over calls has no local heartbeat/freshness guard. Check whether browser records can remain active after disconnect; upstream filtering is unknown.");
        const defaults = descendants(body, child => ts.isPropertyAssignment(child) && child.name.getText(file) === "callTimes" &&
          /\?\?|\|\||\?/.test(child.initializer.getText(file)) && /["']\d{2}:\d{2}["']/.test(child.initializer.getText(file)));
        if (defaults.length) add("default_schedule_activation", defaults[0], defaults[0], "Empty schedules can activate default times",
          "A callTimes fallback supplies literal clock times. Verify explicit pause and unconfirmed onboarding preferences survive normalization before any admission/dispatch.");
        const writes = descendants(body, child => ts.isCallExpression(child) && callName(child) === "mutateStore" &&
          /\.callTimes\s*=/.test(child.getText(file)));
        if (writes.length && !/admit|Capacity|saveFamilySchedule|reserve|transaction|pg_advisory|\.begin\(/i.test(bodyText))
          add("schedule_write_without_admission", writes[0], writes[0], "Schedule mutation has no visible shared admission",
            "A local schedule write has no admission/capacity service in the same function. Trace every caller and transaction before treating this candidate as a bypass.");
      }
      ts.forEachChild(node, visit);
    };
    visit(file);
  }
  return candidates;
}
