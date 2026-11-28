# Wdrożenie (Cloudflare Workers)

Strona działa jako Worker `quiz-anatomia-uklad-pokarmowy`. Pliki z `app/` są wgrane jako moduły (spakowane gzipem) i serwowane przez prosty router (`worker-szablon.js`). Wersja jednoplikowa przekierowuje do pliku w repozytorium na GitHubie.

Alternatywa: `npx wrangler deploy --assets app --name quiz-anatomia-uklad-pokarmowy --compatibility-date 2026-11-01` (wymaga zalogowania wranglera).
