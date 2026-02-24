import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router'
import { SearchPage } from './pages/SearchPage/SearchPage'
import './resets.less'
import './index.less'

const router = createBrowserRouter([
    {
        path: '/',
        element: <SearchPage />,
    },
])

createRoot(document.getElementById('root')!).render(
    <StrictMode>
        <RouterProvider router={router} />
    </StrictMode>
)
