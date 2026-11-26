# HelpMap BD implementation checklist

This checklist tracks delivery against the project brief. The initial implementation is an MVP that can run locally with Docker Compose.

- [x] Monorepo layout, configuration template, local Docker services, and setup documentation
- [x] Django/DRF public API with privacy-separated serializers, anonymous requests, comments, offers, reports, filtering, stats, OpenAPI, and capability management
- [x] MySQL-ready relational models, migrations generated at startup, Django Admin moderation
- [x] Local district GeoJSON and district seeding command
- [x] React/TypeScript map-first public experience, request submission/detail, comments, offers, and management flow
- [ ] Production CAPTCHA provider and abuse scoring
- [ ] Full Bangla translation coverage and accessibility audit
- [ ] Production reverse proxy/TLS deployment and observability
- [ ] Automated end-to-end and responsive browser coverage

## Architecture

`backend/` is a Django REST Framework service. A single `core` app owns the initial normalized domain models and API; it uses MySQL in Compose and SQLite for lightweight local development. The public API is versioned at `/api/v1/`; moderation remains in Django Admin. The public request serializer never returns private contact data, management-token hashes, or precise coordinates. Public map positions are stable district centers.

`frontend/` is a Vite React TypeScript app. Leaflet lazily loads local Bangladesh district polygons and API-provided request pins. All public interaction is anonymous. A private capability is held only in the `/manage/:capability` browser route and sent in an authorization header.

The district boundary source and license are recorded in `data/bangladesh/README.md`.
