# AI Slop vs. Human Craft — Side-by-Side Reference

Use this catalog to spot synthetic UI tropes during design reviews or refactors.

## 1. Hero Section
- **Slop**: Centered text + pulsing `✨ AI-Powered Platform` pill + `from-purple-600 to-blue-500 bg-clip-text text-transparent` + floating `blur-3xl` blobs + *"Unleash the power of next-generation AI"* + `Get Started Free 🚀` / `Learn More`.
- **Craft**: Asymmetric editorial split or left-aligned masthead on warm paper (`#FAF9F6`) or calibrated charcoal (`#111214`), solid high-contrast display type, concrete value proposition, and action-specific CTAs (`Install CLI`, `Inspect Rules`).

## 2. Feature & Capability Sections
- **Slop**: `grid-cols-3` of identical `rounded-3xl bg-white/5 backdrop-blur-xl shadow-2xl hover:scale-105` cards with colored gradient icon boxes and emojis.
- **Craft**: Numbered specification rows separated by 1px hairlines, or an asymmetric 2-column showcase pairing real interface output with concise technical notes.

## 3. Social Proof & Testimonials
- **Slop**: *"Trusted by 10,000+ innovative teams"* + *"99.99% Uptime"* + *"500% ROI"* + quotes from *"Sarah Jenkins, CTO at TechFlow"*.
- **Craft**: Real verified quotes and benchmarks, or explicit `[Verified Customer Quote]` placeholders until real copy is provided.

## 4. Motion & Accessibility
- **Slop**: `animate-bounce` icons, `hover:scale-105` on static cards, custom `@keyframes` with no reduced-motion guard, `<div onClick>`, pale `text-gray-400` on white.
- **Craft**: Subtle 150ms border/surface transitions on interactive elements only, `@media (prefers-reduced-motion: reduce)`, semantic `<button>` elements, and WCAG >= 4.5:1 text contrast.
