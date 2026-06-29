# Risk Register — AI Astrology Platform

| ID | Riesgo | Probabilidad | Impacto | Severidad | Mitigacion | Owner | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R-001 | API key de OpenAI expuesta en OPENAI_API_KEY.txt (archivo de texto plano en el repo) | alta | alta | critical | Revocar key en platform.openai.com, rotar en .env, agregar *.txt al .gitignore — COMPLETADO parcialmente | Luis | open |
| R-002 | JWT Clerk no se verifica la firma RS256 — cualquier token con sub válido pasa | media | alta | high | Implementar verificación JWKS antes de producción; comentario TODO en dependencies.py:93 | Luis | open |
| R-003 | 6 archivos de backend sin implementar (services_ai, services_pdf, api_v1_interpretations, api_v1_reports, api_v1_sessions, api_v1_payments) — PROJECT_STATUS.md los marca como [x] | alta | alta | high | Crear archivos reales desde el código en STEP_5_6_7_COMPLETE.md | Luis | open |
| R-004 | Frontend con stubs de Clerk (useAuth devuelve token null) — auth no funciona en producción | alta | alta | high | Reemplazar stub con @clerk/nextjs useAuth real | Luis | open |
| R-005 | Código de openai.ChatCompletion.create (deprecated desde v1.0) — fallará en runtime | alta | alta | high | Usar openai.chat.completions.create en services_ai.py | Luis | open |
| R-006 | Modelo anthropic claude-3-opus sin versión — puede cambiar o dejar de estar disponible | media | media | medium | Usar modelo versionado: claude-opus-4-8 o claude-sonnet-4-6 | Luis | open |
| R-007 | URLs hardcodeadas (success_url=example.com) en Stripe checkout — pagos redirigen a sitio incorrecto | alta | alta | high | Leer URLs desde variables de entorno (FRONTEND_URL) | Luis | open |
| R-008 | Costos de IA sin rate limiting ni tope por usuario — riesgo de billing ilimitado | media | alta | high | Implementar rate limiting por tier de suscripción; check_rate_limit es placeholder | Luis | open |
| R-009 | share_url hardcodeada (example.com) en endpoint de compartir carta | alta | media | medium | Leer desde variable FRONTEND_URL en config | Luis | open |
| R-010 | Sin tests automatizados de ningún tipo (unit, integration, e2e) | alta | media | high | Crear tests mínimos para endpoints críticos antes de producción | Luis | open |
| R-011 | birth data (fecha/hora/lugar) almacenada sin política de privacidad documentada | media | alta | medium | Redactar y publicar privacy policy antes de usuarios reales | Luis | open |
| R-012 | Dev bypass (token="dev-token") activo en ENVIRONMENT=development — si llega a prod con wrong env var expone acceso sin auth | baja | alta | medium | Agregar test de configuración que valide ENVIRONMENT != development en producción | Luis | open |
| R-013 | Sin CI/CD — sin pipeline de tests, lint ni build verificado antes de deploy | alta | media | medium | Configurar GitHub Actions mínimo: lint + test + build | Luis | open |
| R-014 | Supabase URLs hardcodeadas en services_pdf.py code snippet — upload a bucket equivocado | alta | media | medium | Usar settings.SUPABASE_URL y settings.SUPABASE_KEY desde config | Luis | open |
