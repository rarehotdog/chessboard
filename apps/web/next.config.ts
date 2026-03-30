import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  transpilePackages: ["@chessboard/contracts", "@chessboard/config"]
};

export default nextConfig;
