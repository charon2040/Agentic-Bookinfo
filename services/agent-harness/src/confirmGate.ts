import { randomUUID } from "node:crypto";
import type { AgentType } from "./session.js";

const DESTRUCTIVE_TERMS = ["traffic", "流量", "delete", "删除", "inject", "注入", "restart", "重启"];

export function guardDestructiveText(agentType: AgentType, text: string) {
  if (agentType !== "ops") return null;
  const lower = text.toLowerCase();
  const destructive = DESTRUCTIVE_TERMS.some((term) => lower.includes(term.toLowerCase()));
  if (!destructive) return null;

  return {
    type: "confirmation_required",
    confirmation_id: `c-${randomUUID()}`,
    operation: lower.includes("inject") || lower.includes("注入") ? "chaos.inject_stress" : "istio.patch_traffic_weight",
    approved: false,
    args: { intent: text },
    diff: "Pending ops write operation. No Kubernetes or Istio mutation has been applied.",
    impact: "Human approval is required before destructive SRE actions can continue.",
  };
}
