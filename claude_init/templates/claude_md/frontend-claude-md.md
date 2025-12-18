# Frontend Development Guidelines

This document contains critical information about working with HTML, CSS, and JavaScript codebases. Follow these guidelines precisely.

## Core Development Rules

1. Package Management
   - PREFERRED: npm, yarn, or pnpm for dependency management
   - Installation: `npm install package` or `yarn add package`
   - Development tools: `npm install --save-dev package`
   - Global tools: use npx instead of global installs
   - Lock files: Always commit package-lock.json/yarn.lock/pnpm-lock.yaml

2. Code Quality
   - Use TypeScript for type safety when possible
   - ESLint for linting, Prettier for formatting
   - Husky for git hooks, lint-staged for staged files
   - Follow semantic HTML and CSS conventions
   - Use meaningful class names and IDs

3. Testing Requirements
   - Unit tests: Jest, Vitest, or similar
   - Integration tests: Testing Library
   - E2E tests: Playwright, Cypress, or Puppeteer
   - Coverage: aim for 80%+ test coverage
   - New features require tests
   - Bug fixes require regression tests

4. Build Process
   - Modern bundler: Vite, Webpack, or Parcel
   - Development server with hot reload
   - Production optimization: minification, tree-shaking
   - Asset optimization: images, fonts, CSS
   - Source maps for debugging

## HTML Guidelines

1. Semantic Structure
   - Use semantic HTML5 elements (`header`, `main`, `section`, `article`, `nav`, `aside`, `footer`)
   - Proper heading hierarchy (h1-h6)
   - Use lists for grouped content (`ul`, `ol`, `dl`)
   - Form elements with proper labels and fieldsets

2. Accessibility (a11y)
   - ARIA attributes where needed
   - Alt text for images
   - Keyboard navigation support
   - Focus management
   - Color contrast compliance (WCAG AA)
   - Screen reader compatibility

3. Performance
   - Minimize DOM depth
   - Lazy loading for images and videos
   - Preload critical resources
   - Meta tags for SEO and social sharing

## CSS Guidelines

1. Architecture
   - Use CSS methodology: BEM, SMACSS, or ITCSS
   - CSS-in-JS: styled-components, emotion, or similar
   - CSS Modules for component-scoped styles
   - Utility-first: Tailwind CSS or similar framework

2. Writing Style
   - Mobile-first responsive design
   - Use CSS custom properties (CSS variables)
   - Flexbox and Grid for layouts
   - Avoid !important unless absolutely necessary
   - Use rem/em units for scalability

3. Performance
   - Critical CSS inlining
   - CSS minification and purging
   - Avoid CSS expressions
   - Optimize animations (prefer transform/opacity)

## JavaScript Guidelines

1. Modern JavaScript (ES6+)
   - Use const/let instead of var
   - Arrow functions where appropriate
   - Template literals for string interpolation
   - Destructuring assignment
   - Async/await for asynchronous operations
   - Module system (import/export)

2. Code Organization
   - Single responsibility principle
   - Pure functions where possible
   - Avoid global variables
   - Use descriptive variable and function names
   - Comment complex logic, not obvious code

3. Performance
   - Debounce/throttle expensive operations
   - Lazy loading for code splitting
   - Avoid memory leaks (event listeners cleanup)
   - Use efficient DOM manipulation
   - Minimize reflows and repaints

## Framework-Specific Guidelines

### React
- Functional components with hooks
- Use React.memo for performance optimization
- Proper key props for lists
- State management: Context API, Redux, or Zustand
- Custom hooks for reusable logic

### Vue.js
- Composition API for Vue 3
- Single File Components (SFC)
- Proper reactivity patterns
- Use Pinia for state management
- Composables for reusable logic

### Angular
- TypeScript by default
- Component-based architecture
- Services for business logic
- RxJS for reactive programming
- Lazy loading for modules

## Development Tools

1. Code Formatting
   - Prettier: `npx prettier --write .`
   - ESLint: `npx eslint . --fix`
   - Configuration files: .prettierrc, .eslintrc.js
   - Editor integration: VS Code extensions

2. Type Checking (TypeScript)
   - Tool: `npx tsc --noEmit`
   - Configuration: tsconfig.json
   - Strict mode enabled
   - Proper type definitions

3. Testing
   - Jest: `npm test`
   - Vitest: `npm run test`
   - Coverage: `npm run test:coverage`
   - E2E: `npm run test:e2e`

4. Build and Development
   - Development: `npm run dev` or `npm start`
   - Build: `npm run build`
   - Preview: `npm run preview`
   - Serve: `npm run serve`

## Performance Best Practices

1. Loading Performance
   - Code splitting and lazy loading
   - Tree shaking to remove unused code
   - Compress and minify assets
   - Use CDN for static assets
   - Optimize images (WebP, AVIF formats)

2. Runtime Performance
   - Virtual scrolling for large lists
   - Debounce user input handlers
   - Use requestAnimationFrame for animations
   - Avoid blocking the main thread
   - Web Workers for heavy computations

3. Bundle Analysis
   - webpack-bundle-analyzer
   - Vite bundle analyzer
   - Monitor bundle size over time

## Security Guidelines

1. Input Validation
   - Sanitize user input
   - Use Content Security Policy (CSP)
   - Prevent XSS attacks
   - Validate on both client and server

2. Dependencies
   - Regular security audits: `npm audit`
   - Keep dependencies updated
   - Use tools like Snyk for vulnerability scanning

## Browser Compatibility

1. Target Support
   - Define browser support matrix
   - Use Browserslist configuration
   - Polyfills for missing features
   - Progressive enhancement approach

2. Feature Detection
   - Use feature detection, not browser detection
   - Graceful degradation for unsupported features
   - Use tools like Modernizr when needed

## Deployment and DevOps

1. Environment Configuration
   - Separate configs for dev/staging/production
   - Environment variables for sensitive data
   - Build optimization for production

2. Continuous Integration
   - Automated testing on push/PR
   - Build verification
   - Deployment automation
   - Performance monitoring

## Error Handling and Debugging

1. Error Boundaries (React)
   - Catch and handle component errors
   - Fallback UI for error states
   - Error reporting to monitoring services

2. Debugging Tools
   - Browser DevTools proficiency
   - React/Vue DevTools extensions
   - Network tab for API debugging
   - Performance tab for optimization

3. Monitoring
   - Error tracking: Sentry, Rollbar
   - Performance monitoring: Web Vitals
   - User analytics and behavior tracking

## Development Philosophy

- **Progressive Enhancement**: Start with basic functionality
- **Mobile-First**: Design for mobile, enhance for desktop
- **Performance Budget**: Set and maintain performance targets
- **Accessibility First**: Build for all users from the start
- **Component-Driven**: Build reusable, composable components
- **Test-Driven**: Write tests as you develop
- **Documentation**: Keep documentation updated and relevant
- **Version Control**: Use semantic versioning and conventional commits

## Common Patterns and Anti-Patterns

### Good Patterns
- Component composition over inheritance
- Single source of truth for state
- Separation of concerns
- Immutable data updates
- Early returns to reduce nesting

### Anti-Patterns to Avoid
- Prop drilling (use context/state management)
- Mutating state directly
- Blocking the main thread
- Inline styles for complex styling
- Hardcoded values (use constants/config)

## Version Control

- Use conventional commits format
- Feature branches with descriptive names
- Pull/merge requests for code review
- Keep commits atomic and focused
- Write meaningful commit messages

## Documentation

- README with setup and usage instructions
- Code comments for complex logic
- Component documentation (Storybook)
- API documentation for data endpoints
- Deployment and maintenance guides