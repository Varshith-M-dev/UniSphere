/** @type {import('next').NextConfig} */
const isExport = process.env.NEXT_OUTPUT === "export";

const nextConfig = {
  output: isExport ? "export" : undefined,
  trailingSlash: isExport ? true : undefined,
  images: {
    unoptimized: isExport,
  },
};

module.exports = nextConfig;
