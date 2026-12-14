# AI Slop vs. Human Craft — Side-by-Side Reference

Use this catalog to spot synthetic UI tropes during code review or refactoring.

## 1. Hero Section
### Slop
- Centered text with a pulsing `✨ AI-Powered Platform` pill
- `bg-gradient-to-r from-purple-600 via-indigo-500 to-blue-500 bg-clip-text text-transparent`
- Floating `blur-3xl` magenta/cyan circles in the background
- Copy: *"Unleash the power of next-generation AI to elevate your workflow"*
- Two buttons: `Get Started Free 🚀` and `Learn More`

### Craft
- Asymmetric editorial split or tight left-aligned masthead with clear typographic scale
- Solid warm paper (`#FAF9F6`) or calibrated charcoal (`#121316`) surface with a crisp 1px rule
- Copy: *"Lint UI code for generic AI patterns before they ship."*
- Action-specific CTAs: `Install CLI` + `Inspect Rules`

## 2. Feature Grid
### Slop
- `grid-cols-3` of identical `rounded-3xl bg-white/5 backdrop-blur-xl shadow-2xl hover:scale-105` cards
- Each card has a `w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500` icon box with an emoji

### Craft
- Numbered specification rows separated by subtle hairlines, or an asymmetric 2-column showcase pairing real interface output with concise technical notes
- Monochrome 16–20px vector icons only where they genuinely speed scanning

## 3. Social Proof & Testimonials
### Slop
- *"Trusted by 10,000+ innovative teams"* + *"99.99% Uptime"* + *"10x Faster"*
- Quotes from *"Sarah Jenkins, VP at TechFlow"* and *"Marcus Vance, Founder at NexusAI"*

### Craft
- Real customer quotes, verifiable benchmarks, or explicit `[Verified Customer Quote]` placeholders when real copy is not yet supplied

## 4. Typography & Rhythm
### Slop
- Default `Inter` everywhere, `tracking-widest uppercase` eyebrow tags on every block, centered 4-line paragraphs, pale `text-gray-400` on white

### Craft
- Intentional serif + sans or neo-grotesque + mono pairing, tight uppercase tracking (`0.06em–0.08em`), left-aligned body copy capped at `65ch`, WCAG >= 4.5:1 ink contrast
