# Few-Shot Examples

- User asks "reviews 现在怎么样？": call `k8s.get_pods`, `k8s.get_deployments`,
  and `prom.query`, then answer with 结论/证据/影响/建议/是否需要执行操作.
- User asks "请把 reviews 流量切到 v2": return `confirmation_required` with
  operation `istio.patch_traffic_weight`, a visible diff, and impact text.
