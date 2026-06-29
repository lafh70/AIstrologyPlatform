# One Page Brief

## Nombre

AI Astrology Intelligence Platform

## Problema

Astrólogos y entusiastas de la astrología no tienen una herramienta unificada que combine cálculos astronómicos precisos con interpretaciones de IA, gestión de clientes y exportación de reportes profesionales. El flujo actual implica software de escritorio para efemérides, herramientas separadas para redactar interpretaciones y comunicación manual con clientes.

## Resultado esperado

Una plataforma SaaS B2C/B2B donde el usuario crea una carta natal con datos de nacimiento, recibe una interpretación generada por IA, puede exportar un PDF profesional y — si es astrólogo profesional — gestiona citas con clientes y cobra sesiones.

## Usuarios

- **Entusiasta**: persona interesada en astrología que quiere entender su carta natal.
- **Astrólogo profesional**: practica la astrología como servicio, necesita herramientas de CRM, agenda y pagos.
- **Administrador**: gestiona la plataforma (futuro; fuera de MVP).

## Alcance

Incluye:

- Autenticación con Clerk (registro/login).
- Creación y visualización de cartas natales (Swiss Ephemeris).
- Interpretaciones por IA (OpenAI GPT-4 / Anthropic Claude).
- Exportación a PDF (ReportLab + almacenamiento en Supabase).
- CRM básico de sesiones para astrólogos profesionales.
- Pagos y suscripciones con Stripe (4 tiers).

No incluye:

- App móvil nativa.
- Cartas de tránsitos, progresiones y retornos solares en MVP (modelos existen, UI no).
- Automatizaciones multi-paso o workflows.
- Soporte multi-idioma inicial.
- Panel de administración.

## Restricciones

- Equipo: 1 persona (owner).
- Presupuesto: bootstrapped, costos variables de IA deben ser monitoreados.
- Tiempo: MVP desplegado en 48h desde el estado actual.
- Dependencias externas: Swiss Ephemeris (librería local), OpenAI/Anthropic APIs, Stripe, Clerk, Supabase.
- Datos: birth data sensibles (fecha, hora, lugar de nacimiento) — requieren política de privacidad.

## Riesgos

- API key de OpenAI expuesta en archivo de texto — requiere rotación inmediata.
- Firma JWT no verificada (solo se decodifica sin validar firma RS256).
- 6 archivos de backend (AI, PDF, sessions, payments) documentados pero no implementados.
- Costos de IA sin control en caso de uso masivo.
- Frontend con stubs de Clerk (auth no funciona en producción).

## Proximo paso

1. Revocar y rotar la API key de OpenAI comprometida.
2. Implementar los 6 archivos de backend faltantes.
3. Activar Clerk SDK real en el frontend.
4. Deploy a Railway (backend) + Vercel (frontend) con variables de entorno reales.
