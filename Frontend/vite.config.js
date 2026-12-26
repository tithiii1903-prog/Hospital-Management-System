import { defineConfig } from 'vite'
import fs from 'fs'
import path from 'path'

export default defineConfig({
  plugins: [
    {
      name: 'serve-vue-raw',
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          if (req.url.endsWith('.vue')) {
            const filePath = path.join(server.config.root, req.url.split('?')[0])
            if (fs.existsSync(filePath)) {
              res.setHeader('Content-Type', 'text/plain')
              res.end(fs.readFileSync(filePath))
              return
            }
          }
          next()
        })
      }
    }
  ]
})
