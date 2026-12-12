import fs from "node:fs";

function readRootEnv() {
  try {
    return fs.readFileSync(new URL("../.env", import.meta.url), "utf8");
  } catch {
    return "";
  }
}

function getEnvValue(name, fallback = "") {
  if (process.env[name]) {
    return process.env[name];
  }

  const match = readRootEnv()
    .split(/\r?\n/)
    .map((line) => line.trim())
    .find((line) => line && !line.startsWith("#") && line.startsWith(`${name}=`));

  return match ? match.slice(name.length + 1).trim() : fallback;
}

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: {
    NEXT_PUBLIC_API_BASE_URL: getEnvValue("NEXT_PUBLIC_API_BASE_URL"),
    NEXT_PUBLIC_MAP_TILE_URL: getEnvValue("NEXT_PUBLIC_MAP_TILE_URL"),
  },
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "res.cloudinary.com" },
      { protocol: "http", hostname: "localhost" },
    ],
  },
  async rewrites() {
    return [
      { source: "/operator", destination: "/facility" },
      { source: "/operator/:path*", destination: "/facility/:path*" },
    ];
  },
};

export default nextConfig;
