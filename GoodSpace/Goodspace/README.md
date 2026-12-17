# AURA — Customer Frontend (AI-Powered Customer Complaint Management System)

A clean, modern, premium-looking e-commerce customer website built as the customer-facing frontend of an **AI-Powered Customer Complaint Management System**.

---

## 1. Overview & Architectural Philosophy

The customer frontend provides an intuitive, calm e-commerce experience where customers can:
- Browse products across 5 curated categories (50 total products, 10 per category) with authentic INR (₹) pricing
- Filter seamlessly by category, search by name/description, and sort by price
- View rich product specifications, image galleries, and stock availability
- Manage real-time shopping cart with quantity controls and transparent checkout
- View real-time order history and individual order timelines (Ordered → Confirmed → Shipped → Delivered)
- Prominently file complaints directly linked to orders or products
- Track complaint progress through standard customer-facing milestones (Submitted → Under Review → Resolved)
- View official organization resolutions

> **Note on AI Features:** Per architectural design, customer-facing interfaces maintain a clean, trustworthy e-commerce feel. Complex AI sentiment analysis, classification scoring, and triaging reside within the Admin CMS frontend.

---

## 2. Frontend-Only & Zero Mock Business Data

As per specifications, this codebase strictly contains **no hardcoded fake products, orders, customers, or complaints**.
- Data-dependent sections feature high-fidelity, elegant **empty states** (`No products available`, `No orders found`, `No complaints found`, `Your cart is empty`).
- All components (`ProductCard`, `OrderCard`, `ComplaintCard`, etc.) accept dynamic props ready for backend population.
- An API abstraction layer (`src/services/api.js`) provides typed signatures mapped to the future **FastAPI** backend and **PostgreSQL** database.

---

## 3. Design System & Palette

The visual style is **Light + Clean + Classy + Aesthetic + Premium + Minimal**.

### Curated Color Palette
| Token | Hex | Usage |
| :--- | :--- | :--- |
| **Subtle Background** | `#D9D0DE` | Subtle section backgrounds, headers, empty state circular badges |
| **Secondary Surface** | `#BC8DA0` | Cards, subtle accents, borders, UI highlights, and secondary tags |
| **Primary Accent** | `#A04668` | Primary CTA buttons, active navigation states, selected states |
| **Secondary Accent** | `#AB4967` | Hover states, secondary buttons, badge accents |
| **Main Typography** | `#0C1713` | Main headings, body text, navigation labels |
| **Surface White** | `#FFFFFF` / `#FAF8FA` | Crisp card surfaces, input backgrounds |

### Typography
- **Headings:** *Playfair Display* (Editorial Serif)
- **Body / UI:** *Manrope* (Contemporary Geometric Sans-serif)

---

## 4. Application Routes

| Route | Page | Purpose |
| :--- | :--- | :--- |
| `/` | `Home` | Hero banner, value pillars, category highlights, empty featured products, bottom CTA |
| `/products` | `Products` | Product catalog with search bar, category filter, sorting, and dynamic grid |
| `/products/:id` | `ProductDetails` | Product image area, pricing, details, quantity selector, add to cart |
| `/login` | `Login` | Email, password with toggle, remember me, forgot password link |
| `/register` | `Register` | Full name, email, password, confirm password |
| `/cart` | `Cart` | Cart item list layout, order summary breakdown, empty cart state |
| `/checkout` | `Checkout` | Delivery address form, payment method selector (UPI, Card, COD), place order |
| `/orders` | `Orders` | Order history with status badges, order date, total, and OrderCard mapping |
| `/orders/:id` | `OrderDetails` | Order timeline (Ordered → Confirmed → Shipped → Delivered), item breakdown, and prominent **"Raise a Complaint"** CTA |
| `/complaints` | `Complaints` | Complaint history with category tags, status badges, and ComplaintCard mapping |
| `/complaints/new` | `RaiseComplaint` | Complaint submission form: order selector, category dropdown, issue description, attachment dropzone |
| `/complaints/submitted`| `ComplaintSubmitted` | Submission confirmation, ticket reference placeholder, next steps |
| `/complaints/:id` | `ComplaintDetails` | Full complaint details, status timeline (Submitted → Under Review → Resolved), and official resolution card |

---

## 5. Reusable Component Library

The codebase implements a modular component library located in `src/components/`:
- `Navbar.jsx`: Sticky responsive navbar with desktop and mobile slide-down drawer
- `Footer.jsx`: Minimal footer with branding, links, and copyright
- `Button.jsx`: Multi-variant button (`primary`, `secondary`, `outline`, `ghost`, sizes `sm`/`md`/`lg`, loading spinner)
- `Input.jsx`: Clean input with labels, validation hints, icons, and password visibility toggle
- `ProductCard.jsx`: Accepts dynamic product objects with image, title, price, category tag, and add button
- `OrderCard.jsx`: Displays order summary, status badge, items count, total, and action links
- `ComplaintCard.jsx`: Displays ticket ID, category tag, order reference, status badge, and view action
- `StatusBadge.jsx`: Dynamic status badge supporting Pending, Under Review, In Progress, Resolved, Cancelled
- `EmptyState.jsx`: Aesthetic empty state card with icon, title, message, and action CTA
- `LoadingState.jsx`: Skeleton pulse loaders and centered spinner
- `Modal.jsx`: Accessible modal dialog with backdrop blur and escape key listener
- `SearchBar.jsx`: Search input with clear button
- `FilterDropdown.jsx`: Custom styled select dropdown with chevron icon
- `QuantitySelector.jsx`: Minus/plus quantity controls with boundary enforcement

---

## 6. Directory Structure

```text
d:/Projects/Customer (MLIS)/
├── public/
├── src/
│   ├── assets/
│   ├── components/
│   │   ├── Button.jsx
│   │   ├── ComplaintCard.jsx
│   │   ├── EmptyState.jsx
│   │   ├── FilterDropdown.jsx
│   │   ├── Footer.jsx
│   │   ├── Input.jsx
│   │   ├── LoadingState.jsx
│   │   ├── Modal.jsx
│   │   ├── Navbar.jsx
│   │   ├── OrderCard.jsx
│   │   ├── ProductCard.jsx
│   │   ├── QuantitySelector.jsx
│   │   ├── SearchBar.jsx
│   │   └── StatusBadge.jsx
│   ├── layouts/
│   │   └── CustomerLayout.jsx
│   ├── pages/
│   │   ├── Cart.jsx
│   │   ├── Checkout.jsx
│   │   ├── ComplaintDetails.jsx
│   │   ├── Complaints.jsx
│   │   ├── ComplaintSubmitted.jsx
│   │   ├── Home.jsx
│   │   ├── Login.jsx
│   │   ├── NotFound.jsx
│   │   ├── OrderDetails.jsx
│   │   ├── Orders.jsx
│   │   ├── ProductDetails.jsx
│   │   ├── Products.jsx
│   │   ├── RaiseComplaint.jsx
│   │   └── Register.jsx
│   ├── services/
│   │   └── api.js
│   ├── App.jsx
│   ├── index.css
│   └── main.jsx
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

---

## 7. Connecting to the Backend

When the **FastAPI backend** is ready:
1. Set the backend URL in an `.env` file:
   ```env
   VITE_API_BASE_URL=http://localhost:8000/api
   ```
2. The functions in `src/services/api.js` (`productAPI`, `orderAPI`, `complaintAPI`, `authAPI`) are pre-configured to communicate with these endpoints:
   - `GET /api/products` & `GET /api/products/:id`
   - `GET /api/orders` & `GET /api/orders/:id`
   - `POST /api/orders`
   - `GET /api/complaints` & `GET /api/complaints/:id`
   - `POST /api/complaints`
   - `POST /api/auth/login` & `POST /api/auth/register`

---

## 8. Development & Build Scripts

```bash
# Install dependencies
npm install

# Start local development server
npm run dev

# Build production bundle
npm run build

# Preview production build
npm run preview
```
