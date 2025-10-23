# Frontend Guideline Document

This document outlines the frontend setup for the Document Management System (DMS) admin panel. It covers architecture, design principles, styling, components, state management, routing, performance, and testing. By following these guidelines, anyone—technical or non-technical—can understand how the frontend is built and maintained.

## 1. Frontend Architecture

**Overview:**
- We use a Laravel application as our frontend, enhanced with Filament v3 to build a rich admin interface.  
- Filament provides ready-to-use UI components and page builders, so we can focus on domain logic rather than low-level HTML/CSS.
- The frontend runs in its own Docker container, separated from the backend. It communicates purely over RESTful API calls to the FastAPI service.

**Scalability and Maintainability:**
- **Separation of concerns:** All UI code lives in the Laravel project. Business logic and data access happen in the backend service. We avoid mixing responsibilities.
- **Containerization:** Each service (frontend, backend, worker) is isolated. We can scale the frontend by running multiple Laravel containers behind a load balancer.
- **Clear folder structure:** We keep Filament resources (pages, widgets, forms) in dedicated directories. This makes it easy to find and update features.

**Performance:**
- **Server-side rendering:** Laravel renders pages on the server, delivering HTML ready to display.
- **Asset bundling:** We compile CSS and JavaScript with Laravel Mix (Webpack) and use PurgeCSS to strip unused styles.
- **API proxying:** Internal API calls are proxied in Docker, reducing cross-origin overhead in production.

## 2. Design Principles

1. **Usability:**  
   - We follow a consistent layout with clear labels, icons, and actions.  
   - Filament’s built-in navigation and form components provide predictable behavior.

2. **Accessibility:**  
   - Use semantic HTML elements (e.g., `<button>`, `<label>`, `<nav>`).  
   - Include ARIA attributes where needed (e.g., `aria-expanded` on collapsible items).  
   - Ensure color contrast meets WCAG AA standards.

3. **Responsiveness:**  
   - Build mobile-first layouts with Tailwind’s responsive utilities (`sm:`, `md:`, `lg:`).  
   - Tables, forms, and modals adapt to smaller screens automatically via Filament’s grid system.

4. **Consistency:**  
   - All buttons, inputs, and cards follow the same style guide.  
   - We keep iconography uniform by using a single icon set (Feather Icons) across the UI.

## 3. Styling and Theming

**Styling Approach:**
- We use **Tailwind CSS** as our primary styling framework.  
- Custom Blade components leverage the **BEM** naming convention for any additional handcrafted CSS.
- Asset compilation is handled by **Laravel Mix** (Webpack) with **PostCSS** and **PurgeCSS**.

**Theming:**
- We support a light and dark theme toggle.  
- Theme colors and breaks are defined in `tailwind.config.js`.  
- Switching themes updates CSS variables at runtime (`--color-primary`, `--color-background`, etc.).

**Design Style:**
- **Modern flat design** with subtle shadows and rounded corners.
- Avoids skeuomorphic elements.  
- Focus on clear typography and white space.

**Color Palette:**
- Primary: #3B82F6 (blue-500)  
- Secondary: #10B981 (green-500)  
- Accent: #F59E0B (yellow-500)  
- Neutral Dark: #374151 (gray-700)  
- Neutral Light: #F3F4F6 (gray-100)

**Typography:**
- Base font: **Inter**, a clean, modern sans-serif.  
- System fallback: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`.
- Headings and body use consistent line heights (1.5) and font weights as defined in Tailwind.

## 4. Component Structure

**Organization:**
- **app/Filament/Pages/**: Custom pages (e.g., DocumentListPage).  
- **app/Filament/Resources/**: Resources for each domain model (e.g., DocumentResource, UserResource).  
- **resources/views/components/**: Shared Blade components (e.g., `card.blade.php`, `alert.blade.php`).

**Reusability:**
- Build generic elements as Blade components with configurable props (title, icon, status).  
- Filament resources share form and table definitions via traits or base classes.

**Benefits:**
- Clear boundaries between UI pieces.  
- Easy to update or replace one component without affecting others.  
- Encourages consistent look and feel.

## 5. State Management

**Server-Side State:**
- Laravel handles session state, flash messages, and CSRF tokens.

**Client-Side Dynamics:**
- For reactive UI parts, we rely on **Livewire** (bundled with Filament) and **Alpine.js**.  
- Livewire components maintain their own state and re-render only the changed parts of the page.
- Alpine.js provides lightweight interactivity (dropdowns, toggles, modals) without a heavy JS framework.

**Data Fetching:**
- All data is fetched via standard HTTP requests to our FastAPI backend.  
- We pass needed API URLs via environment variables (`MIX_API_BASE_URL`).

## 6. Routing and Navigation

**Routing:**
- Laravel routes are defined in `routes/web.php` for public pages and `routes/admin.php` for Filament.  
- Filament automatically registers resource routes under `/admin` (e.g., `/admin/documents`).

**Navigation Structure:**
- The sidebar menu is configured in `app/Filament/Pages/Dashboard.php` and resource registration.  
- Menu items reflect the Resources (Documents, Users, Settings).  
- Active links are highlighted using Tailwind’s `ring` and `bg` utilities.

**User Flow:**
- Users sign in via Filament’s built-in auth screens.  
- They land on the Dashboard, then navigate to resources via the sidebar.

## 7. Performance Optimization

1. **Asset Optimization:**  
   - PurgeCSS strips unused Tailwind CSS in production builds.  
   - CSS and JS assets are versioned and cached via Laravel Mix.

2. **Lazy Loading:**  
   - Images and large tables use Filament’s lazy pagination.  
   - Components outside the viewport can be deferred with Livewire’s `defer` loading.

3. **Caching:**  
   - We enable route and view caching (`php artisan route:cache`, `view:cache`).  
   - Filament form schemas are cached to reduce boot time.

4. **HTTP/2 and CDN:**  
   - In production, serve assets via a CDN for faster global delivery.  
   - Leverage HTTP/2 for multiplexed requests.

## 8. Testing and Quality Assurance

**Unit & Feature Tests:**
- Use **PHPUnit** and **Pest** for Laravel and Filament tests.  
- Write tests for:
  - Form validation and behavior.  
  - API-driven pages (mocking backend responses).  
  - Blade components rendering.

**Browser Tests:**
- Use **Laravel Dusk** to run end-to-end tests covering login, navigation, and CRUD operations.

**Continuous Integration:**
- On each pull request, run:
  - `composer test` (unit & feature)  
  - `npm ci && npm run prod` (build assets)  
  - `dusk tests` (optional in integration environment)

**Code Quality:**
- Enforce coding style with **PHP-CS-Fixer** and **ESLint/Prettier** for JavaScript.
- Static analysis via **PHPStan** for PHP and **Tailwind Linter** for CSS.

## Conclusion and Overall Frontend Summary

This frontend guideline lays out the blueprint for building, styling, and maintaining the DMS admin panel. By leveraging Laravel, Filament v3, Tailwind CSS, Livewire, and Alpine.js, we achieve a modular, accessible, and responsive interface. Component-based structure and clear separation from the backend streamline development and scaling. Rigorous testing, performance tuning, and design consistency ensure a professional end-user experience while keeping the codebase maintainable and future-proof.