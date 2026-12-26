# Hospital Management System (Frontend)

This is the frontend application for the Hospital Management System, built with Vue 3 and Vite.

## Prerequisites

- Node.js (v16 or higher recommended)
- npm (or yarn/pnpm)

## Installation

1. Navigate to the frontend directory:
   ```bash
   cd Frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

## Configuration

Create a `.env` file in the `Frontend` directory (if it doesn't exist) and add your backend API URL:

```env
VITE_API_URL=http://localhost:5000/api
```

## Development

Start the development server:

```bash
npm run dev
```

The application will be available at `http://localhost:5173` (or another port if 5173 is in use).

## Build

Build the application for production:

```bash
npm run build
```

The production build will be placed in the `dist` directory.

## Running Tests

Run the test suite:

```bash
npm test
```

## Project Structure

```
Frontend/
├── src/
│   ├── components/      # Vue components
│   ├── router/          # Vue Router configuration
│   ├── stores/          # Pinia stores (state management)
│   ├── views/           # Page components
│   ├── App.vue          # Root component
│   ├── main.js          # Application entry point
│   └── ...
├── .env                 # Environment variables
├── package.json         # Project dependencies
└── vite.config.js       # Vite configuration
```

## API Integration

The frontend communicates with the backend API at the URL specified in `VITE_API_URL`. All API requests are handled through the `src/api/axios.js` configuration.

## Notes

- This frontend uses Pinia for state management and Vue Router for navigation.
- Authentication tokens are stored in localStorage.
- All API endpoints are prefixed with `/api`.
