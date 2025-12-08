/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: 'standalone',
  // Ensure API calls work in Docker
  async rewrites() {
    return []
  },
}

module.exports = nextConfig

