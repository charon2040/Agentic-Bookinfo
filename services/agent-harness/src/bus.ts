export function busDescription() {
  return process.env.REDIS_URL
    ? "Redis Streams bus configured"
    : "In-memory bus placeholder";
}
