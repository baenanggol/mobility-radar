import type { NextConfig } from "next";

// GitHub Pages 프로젝트 사이트는 하위 경로(/저장소이름)에서 서비스된다.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || undefined;

const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
  basePath,
};

export default nextConfig;
