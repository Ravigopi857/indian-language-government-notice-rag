import { defineConfig } from "vitest/config";

export default defineConfig({
  envDir: "..",
  esbuild: {
    jsx: "automatic",
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/test/setup.ts",
  },
});

