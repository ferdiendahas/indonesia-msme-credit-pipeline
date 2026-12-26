import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// base "./" bikin path aset relatif, jadi jalan di sub-path GitHub Pages juga.
export default defineConfig({ plugins: [react()], base: "./" });
