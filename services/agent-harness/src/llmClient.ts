export function selectedModel(model?: string) {
  return model ?? process.env.DEFAULT_MODEL ?? "mock:scripted";
}
