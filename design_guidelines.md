{
  "product": {
    "name": "PalletFlipApp",
    "type": "mobile_web_app",
    "design_personality": [
      "professional",
      "fast workflow",
      "trustworthy (pricing + money)",
      "camera-first",
      "quietly premium (not flashy)"
    ],
    "north_star": "Reduce time-to-listing: shoot 2–6 photos → AI analyze → review → post to eBay in under 60 seconds on mobile."
  },
  "inspiration_refs": {
    "reference_links": [
      {
        "title": "Dribbble: Marketplace Mobile App UI (cards, image-first listing patterns)",
        "url": "https://dribbble.com/shots/26974871-Marketplace-Mobile-App-UI-Buy-Sell-Discover-Nearby-Items"
      },
      {
        "title": "Dribbble tag: listing-app (card/list patterns)",
        "url": "https://dribbble.com/tags/listing-app"
      },
      {
        "title": "Dribbble search: seller app ui (dashboards)",
        "url": "https://dribbble.com/search/seller-app-ui"
      }
    ],
    "fusion_direction": "Take marketplace card clarity (Dribbble marketplace UI) + enterprise 'scan & ship' efficiency (warehouse apps) + quiet premium surfaces (soft shadows, crisp type). Avoid loud gradients; use one mild hero wash only."
  },
  "brand_tokens": {
    "fonts": {
      "google_fonts_import": "@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Work+Sans:wght@400;500;600&display=swap');",
      "font_family": {
        "display": "Space Grotesk",
        "body": "Work Sans"
      },
      "usage": {
        "h1_h2": "Space Grotesk (600-700)",
        "ui_body": "Work Sans (400-600)",
        "numbers_pricing": "Space Grotesk (700) for price emphasis"
      },
      "type_scale_tailwind": {
        "h1": "text-4xl sm:text-5xl lg:text-6xl",
        "h2": "text-base md:text-lg",
        "body": "text-sm sm:text-base",
        "small": "text-xs sm:text-sm"
      }
    },
    "color_system": {
      "notes": "Professional light theme. Ocean-teal accent for trust + action. Warm amber for pricing highlights. No purple. Gradients only as mild section wash (<=20% viewport).",
      "css_variables": {
        "--background": "210 33% 98%",
        "--foreground": "222 47% 11%",
        "--card": "0 0% 100%",
        "--card-foreground": "222 47% 11%",
        "--popover": "0 0% 100%",
        "--popover-foreground": "222 47% 11%",
        "--primary": "186 78% 32%",
        "--primary-foreground": "0 0% 100%",
        "--secondary": "210 25% 96%",
        "--secondary-foreground": "222 47% 11%",
        "--muted": "210 25% 96%",
        "--muted-foreground": "215 16% 40%",
        "--accent": "173 58% 93%",
        "--accent-foreground": "186 78% 20%",
        "--destructive": "0 72% 50%",
        "--destructive-foreground": "0 0% 100%",
        "--border": "214 20% 90%",
        "--input": "214 20% 90%",
        "--ring": "186 78% 32%",
        "--radius": "0.9rem",
        "--success": "158 64% 36%",
        "--warning": "38 92% 50%",
        "--info": "202 83% 40%"
      },
      "palette_hex_suggestions": {
        "bg": "#F6F9FC",
        "surface": "#FFFFFF",
        "text": "#0F172A",
        "muted_text": "#475569",
        "primary_teal": "#0F8A8A",
        "primary_teal_dark": "#0A5D5D",
        "accent_mint": "#D7F4EF",
        "price_amber": "#F59E0B",
        "border": "#E2E8F0"
      },
      "allowed_gradients": {
        "hero_wash": "bg-[radial-gradient(60%_50%_at_20%_0%,rgba(15,138,138,0.16)_0%,rgba(15,138,138,0.00)_60%),radial-gradient(40%_30%_at_85%_15%,rgba(245,158,11,0.12)_0%,rgba(245,158,11,0.00)_60%)]"
      },
      "shadows": {
        "soft": "shadow-[0_8px_30px_rgba(15,23,42,0.06)]",
        "lift": "shadow-[0_14px_45px_rgba(15,23,42,0.10)]",
        "ring_focus": "focus-visible:ring-2 focus-visible:ring-[hsl(var(--ring))] focus-visible:ring-offset-2"
      }
    },
    "spacing": {
      "principles": [
        "Mobile-first: generous spacing; use 2–3x more space than feels necessary.",
        "Touch targets >=44px (min-h-11).",
        "Forms: keep 1 primary action per screen."
      ],
      "layout": {
        "page_padding": "px-4 sm:px-6",
        "section_spacing": "py-6 sm:py-8",
        "stack_gap": "gap-3 sm:gap-4",
        "card_padding": "p-4 sm:p-5"
      }
    },
    "radius_and_borders": {
      "radius": {
        "card": "rounded-2xl",
        "button": "rounded-xl",
        "input": "rounded-xl",
        "chip": "rounded-full"
      },
      "borders": "border border-slate-200/70"
    }
  },
  "layout_and_navigation": {
    "mobile_app_shell": {
      "top_app_bar": {
        "pattern": "Sticky top bar with title + contextual action (Help/Settings).",
        "tailwind": "sticky top-0 z-30 bg-white/80 backdrop-blur border-b border-slate-200/60",
        "data_testid": "app-topbar"
      },
      "bottom_nav": {
        "pattern": "3–4 icons max: Dashboard, New Listing, Listings, Settings. Use shadcn Button (ghost) + lucide icons.",
        "tailwind": "fixed bottom-0 left-0 right-0 z-30 bg-white/90 backdrop-blur border-t border-slate-200/60",
        "data_testid": "bottom-nav"
      }
    },
    "stepper": {
      "pattern": "Upload → Details → Analyze → Review → Post. Show as compact horizontal stepper with current step pill + progress.",
      "use_components": ["/app/frontend/src/components/ui/progress.jsx", "/app/frontend/src/components/ui/badge.jsx"],
      "data_testid": "listing-stepper"
    },
    "grid_system": {
      "mobile": "single column; cards full-width",
      "desktop": "max-w-5xl mx-auto; 12-col grid: left=workflow, right=preview (sticky) on results/review",
      "tailwind": {
        "container": "max-w-5xl mx-auto",
        "desktop_split": "lg:grid lg:grid-cols-[1.05fr_.95fr] lg:gap-6"
      }
    }
  },
  "key_pages_and_components": {
    "landing_login": {
      "goal": "Instant trust + one-tap Google sign-in.",
      "layout": "Hero headline + 3 bullets + sign-in card. Keep hero wash gradient to <=20% viewport.",
      "components": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/separator.jsx"
      ],
      "cta_button": {
        "style": "Primary teal, tall, thumb-friendly",
        "tailwind": "min-h-11 w-full rounded-xl bg-[hsl(var(--primary))] text-white hover:bg-[hsl(186_78%_28%)]",
        "data_testid": "google-auth-button"
      }
    },
    "dashboard": {
      "layout": "Top: 'New Listing' primary card. Then recent listings list with status pills (Draft/Posted/Error).",
      "components": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/badge.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/scroll-area.jsx"
      ],
      "cards": {
        "quick_action": "Card with icon + CTA; subtle lift on hover (desktop) only",
        "tailwind": "rounded-2xl border border-slate-200/70 bg-white p-5 shadow-[0_8px_30px_rgba(15,23,42,0.06)]"
      },
      "data_testids": {
        "new_listing": "dashboard-new-listing-card",
        "recent_list": "dashboard-recent-listings"
      }
    },
    "upload_flow": {
      "camera_first": "Use input type=file accept=image/* capture=environment for mobile; allow gallery fallback.",
      "layout": "Large dropzone/button → thumbnails grid (2–6) with reorder + remove.",
      "components": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/carousel.jsx",
        "/app/frontend/src/components/ui/aspect-ratio.jsx",
        "/app/frontend/src/components/ui/dialog.jsx",
        "/app/frontend/src/components/ui/progress.jsx"
      ],
      "thumbnail_treatment": {
        "pattern": "Use AspectRatio 1:1 with rounded-xl; show index badge and a small remove button.",
        "tailwind": "relative overflow-hidden rounded-xl border border-slate-200/70 bg-slate-50"
      },
      "data_testids": {
        "file_input": "listing-photo-file-input",
        "thumbnail": "listing-photo-thumbnail",
        "remove_photo": "listing-photo-remove-button",
        "analyze_cta": "listing-analyze-button"
      }
    },
    "product_details": {
      "layout": "Condition select + notes textarea + optional toggles (keep original backgrounds by default OFF).",
      "components": [
        "/app/frontend/src/components/ui/select.jsx",
        "/app/frontend/src/components/ui/textarea.jsx",
        "/app/frontend/src/components/ui/switch.jsx",
        "/app/frontend/src/components/ui/label.jsx",
        "/app/frontend/src/components/ui/card.jsx"
      ],
      "data_testids": {
        "condition_select": "listing-condition-select",
        "notes": "listing-notes-textarea"
      }
    },
    "analysis_processing": {
      "layout": "Full-screen state with progress, step messages (Uploading → Removing background → Pulling comps → Drafting copy).",
      "components": [
        "/app/frontend/src/components/ui/progress.jsx",
        "/app/frontend/src/components/ui/skeleton.jsx",
        "/app/frontend/src/components/ui/card.jsx"
      ],
      "micro_interaction": "Use animated dots + progress increments; prefer reduced motion when user has it enabled.",
      "data_testid": "analysis-processing-screen"
    },
    "results_review_edit": {
      "layout": "Left: editable fields (title, description, price). Right: image comparison + pricing card.",
      "components": [
        "/app/frontend/src/components/ui/tabs.jsx",
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/input.jsx",
        "/app/frontend/src/components/ui/textarea.jsx",
        "/app/frontend/src/components/ui/table.jsx",
        "/app/frontend/src/components/ui/badge.jsx",
        "/app/frontend/src/components/ui/toggle-group.jsx"
      ],
      "image_compare": {
        "pattern": "Tabs: Original | Background Removed. Inside each tab use Carousel for multi images. Provide 'Use this set' toggle.",
        "data_testids": {
          "image_tabs": "results-image-tabs",
          "use_processed_toggle": "results-use-processed-images-toggle"
        }
      },
      "pricing": {
        "pattern": "Recommended price big number + range + comps table.",
        "emphasis_tailwind": "text-3xl font-bold tracking-tight text-slate-900",
        "highlight": "Use amber badge for 'Recommended'"
      },
      "data_testids": {
        "title_input": "listing-title-input",
        "description_textarea": "listing-description-textarea",
        "price_input": "listing-price-input",
        "comps_table": "pricing-comps-table"
      }
    },
    "ebay_connection": {
      "layout": "If not connected, show blocking callout card with Connect button and explanation.",
      "components": [
        "/app/frontend/src/components/ui/alert.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/card.jsx"
      ],
      "data_testid": "ebay-connect-card"
    },
    "confirmation": {
      "layout": "Success card + listing link + 'Create another' primary.",
      "components": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/sonner.jsx"
      ],
      "data_testids": {
        "success_message": "post-success-message",
        "ebay_listing_link": "ebay-listing-link",
        "create_another": "create-another-listing-button"
      }
    },
    "settings": {
      "layout": "Account section (Google) + eBay connection management + preferences.",
      "components": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/separator.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/switch.jsx"
      ],
      "data_testid": "settings-screen"
    }
  },
  "component_library_map": {
    "shadcn_primary": {
      "button": "/app/frontend/src/components/ui/button.jsx",
      "card": "/app/frontend/src/components/ui/card.jsx",
      "input": "/app/frontend/src/components/ui/input.jsx",
      "textarea": "/app/frontend/src/components/ui/textarea.jsx",
      "select": "/app/frontend/src/components/ui/select.jsx",
      "tabs": "/app/frontend/src/components/ui/tabs.jsx",
      "dialog": "/app/frontend/src/components/ui/dialog.jsx",
      "drawer": "/app/frontend/src/components/ui/drawer.jsx",
      "sheet": "/app/frontend/src/components/ui/sheet.jsx",
      "progress": "/app/frontend/src/components/ui/progress.jsx",
      "skeleton": "/app/frontend/src/components/ui/skeleton.jsx",
      "toast": "Use sonner: /app/frontend/src/components/ui/sonner.jsx"
    },
    "avoid_html_components": ["native select dropdowns", "native toast implementations"],
    "icons": {
      "library": "lucide-react",
      "notes": "No emoji icons."
    }
  },
  "motion_and_microinteractions": {
    "library": {
      "recommended": "framer-motion",
      "install": "npm i framer-motion",
      "usage": "Use for step transitions, upload thumbnail entrance, and subtle button press scale. Respect prefers-reduced-motion."
    },
    "principles": [
      "No transition:all. Only transition-colors/opacity/shadow.",
      "Buttons: press scale-95 (motion), hover shadow lift (desktop only).",
      "Upload thumbnails: animate-in (fade + slight y) stagger.",
      "Processing: determinate progress if possible; else skeleton + status text cycling."
    ],
    "tailwind_snippets": {
      "button_interaction": "transition-colors duration-150 active:scale-[0.98]",
      "card_hover": "sm:hover:shadow-[0_14px_45px_rgba(15,23,42,0.10)] sm:hover:-translate-y-[1px] transition-shadow duration-200",
      "safe_transition": "transition-colors transition-shadow transition-opacity"
    }
  },
  "data_visualization": {
    "pricing_comps": {
      "library": "recharts",
      "install": "npm i recharts",
      "use": "Optional small 'Price vs Sold Count' mini chart on Results (desktop + collapsible on mobile). Keep it tiny and readable.",
      "empty_state": "If no comps, show Card with muted text + retry button.",
      "data_testid": "pricing-mini-chart"
    }
  },
  "accessibility": {
    "requirements": [
      "Touch targets >= 44px.",
      "All inputs have visible labels (shadcn Label).",
      "Focus rings visible on all interactive elements.",
      "Color contrast WCAG AA for text.",
      "Provide aria-live region for processing status updates.",
      "Provide alt text for all images; for thumbnails use 'Product photo 1 of N'."
    ]
  },
  "states_and_feedback": {
    "toasts": {
      "use": "sonner",
      "success": "Posted to eBay successfully",
      "error": "Something went wrong. Your draft is saved.",
      "data_testid": "global-toast"
    },
    "empty_states": [
      "Dashboard empty recent listings: show illustration-lite card + CTA",
      "No comps returned: show actionable explanation + manual price input"
    ],
    "error_recovery": "Always preserve user inputs as draft in local state; never wipe on error. Provide 'Retry analyze' + 'Edit manually'."
  },
  "implementation_notes_for_main_agent": {
    "css_updates": [
      "Replace CRA default App.css styles; remove centered header patterns.",
      "Update /frontend/src/index.css :root HSL tokens to match color_system.css_variables.",
      "Add Google Fonts import to index.css and set body font-family to Work Sans; headings use Space Grotesk via Tailwind className or CSS utility."
    ],
    "testing": {
      "rule": "All interactive and key informational elements MUST include data-testid.",
      "naming": "kebab-case describing role (e.g., data-testid=\"listing-analyze-button\")."
    },
    "forms": {
      "guidance": "Use shadcn Form if available for consistent spacing/errors. Keep forms single-column on mobile."
    },
    "performance": [
      "Compress previews client-side if needed; lazy load image grids.",
      "Use object-fit cover for thumbnails; avoid layout shift using AspectRatio.",
      "Keep processing screen lightweight (Skeleton + Progress)."
    ]
  },
  "image_urls": {
    "landing_hero_background": [
      {
        "url": "https://images.unsplash.com/photo-1598932014592-4b8b7df7835e?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA1OTN8MHwxfHNlYXJjaHwxfHxjbGVhbiUyMG1pbmltYWwlMjB3YXJlaG91c2UlMjBpbnZlbnRvcnklMjBzY2FubmluZ3xlbnwwfHx8dGVhbHwxNzcxMTEyMjg4fDA&ixlib=rb-4.1.0&q=85",
        "category": "landing",
        "description": "Abstract warehouse exterior; use as subtle blurred hero backdrop behind login card (opacity 0.12)."
      }
    ],
    "dashboard_ambient": [
      {
        "url": "https://images.unsplash.com/photo-1601912552080-0fb89fd08042?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2OTV8MHwxfHNlYXJjaHwxfHxzbWFsbCUyMGJ1c2luZXNzJTIwcmVzZWxsZXIlMjBwYWNraW5nJTIwcHJvZHVjdHMlMjB3YXJlaG91c2V8ZW58MHx8fGJsdWV8MTc3MTExMjI4MXww&ixlib=rb-4.1.0&q=85",
        "category": "dashboard",
        "description": "Forklift/warehouse vibe; use as optional header image for desktop dashboard only (height 120px, heavily dimmed)."
      }
    ]
  }
}

<General UI UX Design Guidelines>  
    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms
    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text
   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json

 **GRADIENT RESTRICTION RULE**
NEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc
NEVER use dark gradients for logo, testimonial, footer etc
NEVER let gradients cover more than 20% of the viewport.
NEVER apply gradients to text-heavy content or reading areas.
NEVER use gradients on small UI elements (<100px width).
NEVER stack multiple gradient layers in the same viewport.

**ENFORCEMENT RULE:**
    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors

**How and where to use:**
   • Section backgrounds (not content backgrounds)
   • Hero section header content. Eg: dark to light to dark color
   • Decorative overlays and accent elements only
   • Hero section with 2-3 mild color
   • Gradients creation can be done for any angle say horizontal, vertical or diagonal

- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**

</Font Guidelines>

- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. 
   
- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.

- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.
   
- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly
    Eg: - if it implies playful/energetic, choose a colorful scheme
           - if it implies monochrome/minimal, choose a black–white/neutral scheme

**Component Reuse:**
	- Prioritize using pre-existing components from src/components/ui when applicable
	- Create new components that match the style and conventions of existing components when needed
	- Examine existing components to understand the project's component patterns before creating new ones

**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component

**Best Practices:**
	- Use Shadcn/UI as the primary component library for consistency and accessibility
	- Import path: ./components/[component-name]

**Export Conventions:**
	- Components MUST use named exports (export const ComponentName = ...)
	- Pages MUST use default exports (export default function PageName() {...})

**Toasts:**
  - Use `sonner` for toasts"
  - Sonner component are located in `/app/src/components/ui/sonner.tsx`

Use 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.
</General UI UX Design Guidelines>
