import { useState, useRef, useEffect, KeyboardEvent } from "react";
import {
  Compass,
  ChevronDown,
  ChevronRight,
  ChevronLeft,
  Paperclip,
  Calendar,
  Plane,
  Hotel,
  X,
  Send,
  Clock,
  Zap,
  Check,
  Utensils,
  Mountain,
  Wifi,
  Database,
  Search,
  Brain,
  Bot,
  Circle,
} from "lucide-react";

// ─── Types ────────────────────────────────────────────────────────────────────

type Persona = {
  id: string;
  name: string;
  fullKey: string;
  style: string;
  tags: { emoji: string; label: string }[];
  initial: string;
  color: string;
  bg: string;
};

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
};

type LogEntry = {
  id: string;
  tool: "tavily" | "mem0" | "openai" | "redis" | "agent";
  emoji: string;
  text: string;
  time: string;
  status: "running" | "done";
};

type ItineraryItem = {
  id: string;
  type: "flight" | "hotel" | "activity" | "meal";
  title: string;
  detail: string;
  time: string;
  price?: string;
  status: "confirmed" | "suggested";
};

type ItineraryDay = {
  day: number;
  date: string;
  location: string;
  items: ItineraryItem[];
};

// ─── Personas (real ones from the app) ───────────────────────────────────────

const personas: Persona[] = [
  {
    id: "alex",
    name: "Alex",
    fullKey: "Alex_Budget_Backpacker",
    style: "Budget Backpacker",
    tags: [
      { emoji: "🎒", label: "Budget" },
      { emoji: "🗺️", label: "Hostels" },
      { emoji: "🚆", label: "Rail Passes" },
    ],
    initial: "A",
    color: "#059669",
    bg: "#ECFDF5",
  },
  {
    id: "mark",
    name: "Mark",
    fullKey: "Mark",
    style: "Business Traveler",
    tags: [
      { emoji: "💼", label: "Business" },
      { emoji: "🏨", label: "4-Star Hotels" },
      { emoji: "⏱️", label: "Efficiency" },
    ],
    initial: "M",
    color: "#2563EB",
    bg: "#EFF6FF",
  },
  {
    id: "samantha",
    name: "Samantha",
    fullKey: "Samantha_Luxury_Traveler",
    style: "Luxury Traveler",
    tags: [
      { emoji: "✨", label: "Luxury" },
      { emoji: "✈️", label: "First Class" },
      { emoji: "🏨", label: "5-Star Hotels" },
    ],
    initial: "S",
    color: "#D97706",
    bg: "#FFFBEB",
  },
  {
    id: "shreya",
    name: "Shreya",
    fullKey: "Shreya",
    style: "Adventure Seeker",
    tags: [
      { emoji: "🧗", label: "Adventure" },
      { emoji: "🏕️", label: "Camping" },
      { emoji: "🌿", label: "Eco Travel" },
    ],
    initial: "Sh",
    color: "#7C3AED",
    bg: "#F5F3FF",
  },
];

// ─── Tech stack ───────────────────────────────────────────────────────────────

const techStack = [
  { id: "openai",    label: "OpenAI",     color: "#10a37f", dot: "#10a37f" },
  { id: "mem0",      label: "Mem0",       color: "#6366F1", dot: "#6366F1" },
  { id: "tavily",    label: "Tavily",     color: "#F59E0B", dot: "#F59E0B" },
  { id: "redis",     label: "Redis",      color: "#DC2626", dot: "#DC2626" },
  { id: "microsoft", label: "Agent FW",   color: "#0078D4", dot: "#0078D4" },
];

// ─── Seed data ────────────────────────────────────────────────────────────────

const seedMessages: Message[] = [
  {
    id: "1",
    role: "user",
    content: "Plan me a 3-day trip to Barcelona on a tight budget — under $500 total including flights from NYC.",
    timestamp: "10:14 AM",
  },
  {
    id: "2",
    role: "assistant",
    content:
      "Barcelona on $500 is absolutely doable — I have done the math.\n\n**Flights:** Spirit Airlines JFK → BCN on Thursday, Sept 12 — **$187 round-trip** (carry-on included). Book within 48 hours; this price will not hold.\n\n**Accommodation:** Generator Barcelona in Sant Pere puts you 8 minutes from the Gothic Quarter. Beds from **$22/night** — clean, social, and the rooftop bar is genuinely great. 3 nights = $66.\n\n**Daily budget:**\n- Food: ~$25/day (Mercat stalls, bocadillos, tapas bars)\n- Transport: €11.35 T-Casual 10-trip metro card covers everything\n- Sagrada Família: €26 booked online — skip the queue, worth it\n- Park Güell free zone: €0\n\n**Total estimate: ~$420.** Leaves you €70 for a glass of cava at sunset on Barceloneta. I have added the full itinerary — want me to refine it?",
    timestamp: "10:14 AM",
  },
  {
    id: "3",
    role: "user",
    content: "Are there any music festivals happening that weekend?",
    timestamp: "10:17 AM",
  },
  {
    id: "4",
    role: "assistant",
    content:
      "**Yes — and you are in luck.** La Mercè Festival runs Sept 11–15, Barcelona's biggest free annual celebration. Street concerts, fire runs, human towers, and open-air stages across the city. The main stage at Parc de la Ciutadella typically hosts headliners.\n\nI have updated your Day 2 itinerary to include the evening concert. No ticket needed, zero extra cost — it fits perfectly after Sagrada Família.",
    timestamp: "10:18 AM",
  },
];

const seedLogs: LogEntry[] = [
  { id: "1", tool: "mem0",   emoji: "🧠", text: "Recalling Alex's past preference for budget hostels",       time: "10:14 AM", status: "done" },
  { id: "2", tool: "tavily", emoji: "🔍", text: "Searching flights JFK → BCN (Sept 11–14)",                  time: "10:14 AM", status: "done" },
  { id: "3", tool: "redis",  emoji: "⚡", text: "Cache hit: Barcelona hostel index (TTL 6h)",                 time: "10:14 AM", status: "done" },
  { id: "4", tool: "openai", emoji: "💬", text: "Generating budget itinerary with $500 constraint",           time: "10:14 AM", status: "done" },
  { id: "5", tool: "mem0",   emoji: "📝", text: "Updating memory: Alex interested in Barcelona late Sept",    time: "10:14 AM", status: "done" },
  { id: "6", tool: "tavily", emoji: "🔍", text: "Fetching live events for Barcelona Sept 12–14",              time: "10:17 AM", status: "done" },
  { id: "7", tool: "agent",  emoji: "🎉", text: "Matched La Mercè Festival — updating itinerary",             time: "10:18 AM", status: "done" },
];

const itinerary: ItineraryDay[] = [
  {
    day: 1,
    date: "Thu, Sept 12",
    location: "Departure from NYC",
    items: [
      { id: "f1", type: "flight",   title: "Spirit NK1842",          detail: "JFK → BCN · Departs 10:45 PM",        time: "10:45 PM", price: "$187 r/t", status: "confirmed" },
    ],
  },
  {
    day: 2,
    date: "Fri, Sept 13",
    location: "Arrival & Architecture",
    items: [
      { id: "h1", type: "hotel",    title: "Generator Barcelona",    detail: "Check-in · Sant Pere district",        time: "2:00 PM",  price: "$22/night", status: "confirmed" },
      { id: "a1", type: "activity", title: "Sagrada Família",        detail: "Gaudí masterpiece · Pre-booked",       time: "4:30 PM",  price: "€26",       status: "confirmed" },
      { id: "a2", type: "activity", title: "La Mercè Festival",      detail: "Parc de la Ciutadella · Main stage",   time: "9:00 PM",  price: "Free",      status: "suggested" },
    ],
  },
  {
    day: 3,
    date: "Sat, Sept 14",
    location: "Park Güell & Barceloneta",
    items: [
      { id: "m1", type: "meal",     title: "Mercat de la Boqueria",  detail: "Breakfast · Fresh juice & croissant",  time: "9:00 AM",  price: "~€5",       status: "suggested" },
      { id: "a3", type: "activity", title: "Park Güell",             detail: "Free zone · Panoramic city views",     time: "11:00 AM", price: "Free",      status: "suggested" },
      { id: "a4", type: "activity", title: "Barceloneta Beach",      detail: "Afternoon swim · Sunset cava",         time: "4:30 PM",  price: "Free",      status: "suggested" },
    ],
  },
  {
    day: 4,
    date: "Sun, Sept 15",
    location: "Departure",
    items: [
      { id: "f2", type: "flight",   title: "Spirit NK1843",          detail: "BCN → JFK · Departs 11:20 AM",        time: "11:20 AM", price: "Incl.",      status: "confirmed" },
    ],
  },
];

// ─── Config maps ──────────────────────────────────────────────────────────────

const itemConfig = {
  flight:   { Icon: Plane,    color: "#1E3A8A", bg: "#EFF6FF" },
  hotel:    { Icon: Hotel,    color: "#059669", bg: "#ECFDF5" },
  activity: { Icon: Mountain, color: "#7C3AED", bg: "#F5F3FF" },
  meal:     { Icon: Utensils, color: "#D97706", bg: "#FFFBEB" },
};

const toolColor: Record<LogEntry["tool"], string> = {
  openai:  "#10a37f",
  mem0:    "#6366F1",
  tavily:  "#F59E0B",
  redis:   "#DC2626",
  agent:   "#059669",
};

const toolLabel: Record<LogEntry["tool"], string> = {
  openai:  "OpenAI",
  mem0:    "Mem0",
  tavily:  "Tavily",
  redis:   "Redis",
  agent:   "Agent",
};

// ─── Helpers ──────────────────────────────────────────────────────────────────

function nowTime() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function parseMarkdown(text: string) {
  return text.split(/(\*\*[^*]+\*\*)/g).map((chunk, i) =>
    chunk.startsWith("**") && chunk.endsWith("**")
      ? <strong key={i} className="font-semibold">{chunk.slice(2, -2)}</strong>
      : <span key={i}>{chunk}</span>
  );
}

// ─── Sub-components ───────────────────────────────────────────────────────────

function PersonaAvatar({ persona, size = "sm" }: { persona: Persona; size?: "sm" | "md" | "lg" }) {
  const cls =
    size === "sm" ? "w-6 h-6 text-[10px]" :
    size === "md" ? "w-8 h-8 text-xs" :
                    "w-10 h-10 text-sm";
  return (
    <div
      className={`${cls} rounded-full flex items-center justify-center font-bold text-white flex-shrink-0`}
      style={{ backgroundColor: persona.color }}
    >
      {persona.initial}
    </div>
  );
}

// ─── App ─────────────────────────────────────────────────────────────────────

export default function App() {
  const [persona, setPersona]           = useState<Persona>(personas[0]);
  const [personaOpen, setPersonaOpen]   = useState(false);
  const [itineraryOpen, setItineraryOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen]   = useState(true);
  const [messages, setMessages]         = useState<Message[]>(seedMessages);
  const [logs, setLogs]                 = useState<LogEntry[]>(seedLogs);
  const [input, setInput]               = useState("");
  const bottomRef  = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 120) + "px";
  }, [input]);

  async function send() {
    const trimmed = input.trim();
    if (!trimmed) return;
    const t = nowTime();
    setMessages(prev => [...prev, { id: Date.now().toString(), role: "user", content: trimmed, timestamp: t }]);
    setLogs(prev => [
      { id: Date.now().toString(), tool: "mem0",   emoji: "🧠", text: `Recalling ${persona.name}'s travel history`, time: t, status: "running" },
      { id: (Date.now()+1).toString(), tool: "tavily", emoji: "🔍", text: `Searching: "${trimmed.slice(0, 38)}${trimmed.length > 38 ? "…" : ""}"`, time: t, status: "running" },
      ...prev,
    ]);
    setInput("");

    try {
      const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
      const response = await fetch(`${apiUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed, user_id: persona.fullKey })
      });

      const data = await response.json();

      if (data.success) {
        setMessages(prev => [
          ...prev,
          {
            id: Date.now().toString(),
            role: "assistant",
            content: data.response,
            timestamp: nowTime(),
          },
        ]);
        setLogs(prev =>
          prev.map(l => l.status === "running" ? { ...l, status: "done" as const } : l)
        );
      } else {
        throw new Error("Chat failed");
      }
    } catch (error) {
      console.error("Chat error:", error);
      setMessages(prev => [
        ...prev,
        {
          id: Date.now().toString(),
          role: "assistant",
          content: "Sorry, I encountered an error. Make sure the backend is running on port 8000.",
          timestamp: nowTime(),
        },
      ]);
    }
  }

  function handleKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send().catch(console.error); }
  }

  return (
    <div
      className="h-screen flex flex-col overflow-hidden bg-background"
      style={{ fontFamily: "'Plus Jakarta Sans', sans-serif" }}
    >
      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <header className="flex items-center justify-between px-5 h-14 border-b border-border bg-card/90 backdrop-blur-md flex-shrink-0 z-30">
        {/* Logo */}
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl bg-primary flex items-center justify-center">
            <Compass className="w-4 h-4 text-primary-foreground" strokeWidth={2.5} />
          </div>
          <div className="flex flex-col leading-none">
            <span className="font-extrabold text-[14px] tracking-tight text-foreground">Vagabond AI</span>
            <span className="text-[10px] text-muted-foreground font-medium">AI Travel Concierge</span>
          </div>
        </div>

        {/* Center nav */}
        <nav className="hidden md:flex items-center gap-1">
          {["Explore", "My Trips", "Inspiration"].map(l => (
            <button key={l} className="px-3.5 py-1.5 text-xs font-medium text-muted-foreground hover:text-foreground hover:bg-muted rounded-full transition-colors">
              {l}
            </button>
          ))}
        </nav>

        {/* Right */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setItineraryOpen(v => !v)}
            className={`hidden sm:flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-full border transition-all duration-200 ${
              itineraryOpen
                ? "bg-primary text-primary-foreground border-primary shadow-sm"
                : "border-border text-muted-foreground hover:text-foreground hover:bg-muted"
            }`}
          >
            <Calendar className="w-3.5 h-3.5" />
            <span>Itinerary</span>
          </button>

          {/* Persona dropdown */}
          <div className="relative">
            <button
              onClick={() => setPersonaOpen(v => !v)}
              className="flex items-center gap-2 pl-1.5 pr-3 py-1 rounded-full border border-border hover:bg-muted transition-colors"
            >
              <PersonaAvatar persona={persona} size="sm" />
              <span className="text-xs font-semibold text-foreground hidden sm:block">{persona.name}</span>
              <ChevronDown className="w-3 h-3 text-muted-foreground" />
            </button>

            {personaOpen && (
              <div className="absolute right-0 top-full mt-2 w-72 bg-card border border-border rounded-2xl shadow-2xl overflow-hidden z-50">
                <div className="px-4 py-3 border-b border-border">
                  <p className="text-[11px] font-semibold text-muted-foreground uppercase tracking-widest">Switch Persona</p>
                </div>
                {personas.map(p => (
                  <button
                    key={p.id}
                    onClick={() => { setPersona(p); setPersonaOpen(false); }}
                    className={`w-full flex items-start gap-3 px-4 py-3.5 hover:bg-muted/50 transition-colors text-left ${persona.id === p.id ? "bg-muted/30" : ""}`}
                  >
                    <PersonaAvatar persona={p} size="lg" />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <p className="text-sm font-bold text-foreground">{p.name}</p>
                        {persona.id === p.id && (
                          <Check className="w-3.5 h-3.5" style={{ color: p.color }} />
                        )}
                      </div>
                      <p className="text-xs text-muted-foreground mb-2">{p.style}</p>
                      <div className="flex flex-wrap gap-1.5">
                        {p.tags.map(tag => (
                          <span
                            key={tag.label}
                            className="flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium"
                            style={{ background: p.bg, color: p.color }}
                          >
                            <span>{tag.emoji}</span>
                            <span>{tag.label}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      </header>

      {/* ── Tech stack bar ─────────────────────────────────────────────────── */}
      <div className="flex items-center justify-center gap-1.5 px-5 py-2 border-b border-border bg-card/50 flex-shrink-0">
        <span className="text-[11px] text-muted-foreground font-medium mr-1.5">Powered by</span>
        {techStack.map(t => (
          <div
            key={t.id}
            className="flex items-center gap-1.5 px-2.5 py-1 rounded-full border border-border bg-background text-[11px] font-semibold"
            style={{ color: t.color }}
          >
            <div className="w-1.5 h-1.5 rounded-full" style={{ background: t.dot }} />
            {t.label}
          </div>
        ))}
      </div>

      {/* ── Body ───────────────────────────────────────────────────────────── */}
      <div className="flex-1 flex overflow-hidden">

        {/* Chat column */}
        <div className="flex-1 min-w-0 flex flex-col">
          <div className="flex-1 overflow-y-auto px-4 pt-6 pb-2" style={{ scrollbarWidth: "none" }}>
            <div className="max-w-2xl mx-auto space-y-5">
              {messages.map(msg => (
                <div key={msg.id} className={`flex gap-3 ${msg.role === "user" ? "flex-row-reverse" : ""}`}>
                  {msg.role === "assistant" ? (
                    <div className="w-8 h-8 rounded-xl bg-primary flex items-center justify-center flex-shrink-0 mt-0.5">
                      <Compass className="w-4 h-4 text-primary-foreground" strokeWidth={2.5} />
                    </div>
                  ) : (
                    <PersonaAvatar persona={persona} size="md" />
                  )}
                  <div className={`max-w-[78%] flex flex-col gap-1 ${msg.role === "user" ? "items-end" : "items-start"}`}>
                    <div className={`px-4 py-3 text-sm leading-relaxed whitespace-pre-line ${
                      msg.role === "user"
                        ? "bg-primary text-primary-foreground rounded-2xl rounded-tr-sm"
                        : "bg-card border border-border text-foreground rounded-2xl rounded-tl-sm shadow-sm"
                    }`}>
                      {parseMarkdown(msg.content)}
                    </div>
                    <span className="text-[11px] text-muted-foreground px-1">{msg.timestamp}</span>
                  </div>
                </div>
              ))}
              <div ref={bottomRef} />
            </div>
          </div>

          {/* Input bar */}
          <div className="px-4 pb-4 pt-2 flex-shrink-0">
            <div className="max-w-2xl mx-auto">
              <div className="flex items-end gap-2 bg-card border border-border rounded-2xl px-4 py-3 shadow-sm focus-within:border-primary/40 transition-colors">
                <button className="text-muted-foreground hover:text-foreground transition-colors flex-shrink-0 mb-0.5" title="Attach file">
                  <Paperclip className="w-4 h-4" />
                </button>
                <button
                  onClick={() => setItineraryOpen(v => !v)}
                  className={`transition-colors flex-shrink-0 mb-0.5 ${itineraryOpen ? "text-primary" : "text-muted-foreground hover:text-foreground"}`}
                  title="Toggle itinerary"
                >
                  <Calendar className="w-4 h-4" />
                </button>
                <textarea
                  ref={textareaRef}
                  rows={1}
                  value={input}
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={handleKey}
                  placeholder={`Ask ${persona.name} something…`}
                  className="flex-1 bg-transparent text-sm text-foreground placeholder:text-muted-foreground resize-none outline-none leading-relaxed"
                  style={{ scrollbarWidth: "none", minHeight: "24px", maxHeight: "120px" }}
                />
                <button
                  onClick={send}
                  disabled={!input.trim()}
                  className="w-8 h-8 rounded-xl bg-primary text-primary-foreground flex items-center justify-center flex-shrink-0 hover:opacity-90 disabled:opacity-40 transition-opacity"
                >
                  <Send className="w-3.5 h-3.5" />
                </button>
              </div>
              <p className="text-center text-[11px] text-muted-foreground/50 mt-2">
                Vagabond AI may make mistakes. Verify critical booking details before purchasing.
              </p>
            </div>
          </div>
        </div>

        {/* ── Itinerary panel ─────────────────────────────────────────────── */}
        <div
          className="flex-shrink-0 border-l border-border bg-card overflow-hidden transition-all duration-300 ease-in-out"
          style={{ width: itineraryOpen ? "360px" : "0px" }}
        >
          <div className="w-[360px] h-full flex flex-col">
            <div className="flex items-center justify-between px-5 py-4 border-b border-border flex-shrink-0">
              <div>
                <h2 className="text-sm font-bold text-foreground">Barcelona Trip</h2>
                <p className="text-xs text-muted-foreground mt-0.5">Sept 12–15 · 4 days</p>
              </div>
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-1 text-[11px] font-semibold rounded-full" style={{ background: "#ECFDF5", color: "#059669" }}>
                  ~$420 est.
                </span>
                <button onClick={() => setItineraryOpen(false)} className="w-7 h-7 flex items-center justify-center rounded-lg hover:bg-muted transition-colors">
                  <X className="w-3.5 h-3.5 text-muted-foreground" />
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto px-5 py-5 space-y-6" style={{ scrollbarWidth: "none" }}>
              {itinerary.map((day, di) => (
                <div key={day.day}>
                  <div className="flex items-center gap-2.5 mb-3">
                    <div className="w-7 h-7 rounded-full bg-primary flex items-center justify-center flex-shrink-0 shadow-sm">
                      <span className="text-[11px] font-bold text-primary-foreground">{day.day}</span>
                    </div>
                    <div>
                      <p className="text-xs font-bold text-foreground">{day.date}</p>
                      <p className="text-[11px] text-muted-foreground">{day.location}</p>
                    </div>
                  </div>
                  <div
                    className="ml-3 pl-5 space-y-2"
                    style={{ borderLeft: di < itinerary.length - 1 ? "2px solid var(--border)" : "2px solid transparent" }}
                  >
                    {day.items.map(item => {
                      const { Icon, color, bg } = itemConfig[item.type];
                      return (
                        <div key={item.id} className="flex items-start gap-3 p-3 rounded-xl border border-border bg-background hover:bg-muted/40 transition-colors">
                          <div className="w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0" style={{ background: bg }}>
                            <Icon className="w-3.5 h-3.5" style={{ color }} strokeWidth={2} />
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-xs font-semibold text-foreground truncate">{item.title}</p>
                            <p className="text-[11px] text-muted-foreground leading-relaxed">{item.detail}</p>
                            <div className="flex items-center gap-1.5 mt-1">
                              <Clock className="w-2.5 h-2.5 text-muted-foreground" />
                              <span className="text-[10px] text-muted-foreground">{item.time}</span>
                              {item.price && (
                                <>
                                  <span className="text-muted-foreground/30">·</span>
                                  <span className="text-[10px] font-semibold" style={{ color }}>{item.price}</span>
                                </>
                              )}
                            </div>
                          </div>
                          <span
                            className="text-[10px] font-semibold px-2 py-0.5 rounded-full flex-shrink-0 mt-0.5"
                            style={item.status === "confirmed" ? { background: "#ECFDF5", color: "#059669" } : { background: "#F5F3FF", color: "#7C3AED" }}
                          >
                            {item.status}
                          </span>
                        </div>
                      );
                    })}
                    {di < itinerary.length - 1 && <div className="h-2" />}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* ── AI Activity sidebar ─────────────────────────────────────────── */}
        <div
          className="flex-shrink-0 border-l border-border bg-card/60 backdrop-blur-sm overflow-hidden transition-all duration-300 ease-in-out"
          style={{ width: sidebarOpen ? "280px" : "40px" }}
        >
          {sidebarOpen ? (
            <div className="w-[280px] h-full flex flex-col">
              <div className="flex items-center justify-between px-4 py-4 border-b border-border flex-shrink-0">
                <div className="flex items-center gap-2">
                  <Zap className="w-3.5 h-3.5 text-primary" strokeWidth={2.5} />
                  <h3 className="text-xs font-bold text-foreground">AI Thought Process</h3>
                </div>
                <button onClick={() => setSidebarOpen(false)} className="w-6 h-6 flex items-center justify-center rounded-lg hover:bg-muted transition-colors">
                  <ChevronRight className="w-3.5 h-3.5 text-muted-foreground" />
                </button>
              </div>

              <div className="flex-1 overflow-y-auto px-3 py-3 space-y-1.5" style={{ scrollbarWidth: "none" }}>
                {logs.map(log => (
                  <div key={log.id} className="flex items-start gap-2.5 px-3 py-2.5 rounded-xl bg-background border border-border hover:border-primary/20 transition-colors">
                    <span className="text-sm leading-none mt-0.5 flex-shrink-0">{log.emoji}</span>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-1.5 mb-0.5">
                        <span
                          className="text-[10px] font-bold px-1.5 py-0.5 rounded"
                          style={{ background: toolColor[log.tool] + "18", color: toolColor[log.tool] }}
                        >
                          {toolLabel[log.tool]}
                        </span>
                        {log.status === "running" && (
                          <span className="text-[10px] text-muted-foreground animate-pulse">running…</span>
                        )}
                      </div>
                      <p className="text-[11px] text-foreground leading-relaxed">{log.text}</p>
                      <p className="text-[10px] text-muted-foreground mt-0.5">{log.time}</p>
                    </div>
                    <div
                      className={`w-1.5 h-1.5 rounded-full flex-shrink-0 mt-1.5 ${log.status === "running" ? "animate-pulse" : ""}`}
                      style={{ backgroundColor: toolColor[log.tool] }}
                    />
                  </div>
                ))}
              </div>

              <div className="px-4 py-3 border-t border-border flex-shrink-0">
                <div className="flex items-center justify-between">
                  <p className="text-[11px] text-muted-foreground">{logs.length} events</p>
                  <div className="flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                    <p className="text-[11px] text-muted-foreground">session active</p>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="w-10 h-full flex flex-col items-center py-4 gap-3">
              <button onClick={() => setSidebarOpen(true)} className="w-6 h-6 flex items-center justify-center rounded-lg hover:bg-muted transition-colors" title="Show AI Thought Process">
                <ChevronLeft className="w-3.5 h-3.5 text-muted-foreground" />
              </button>
              <div className="flex-1 flex items-center justify-center">
                <span className="text-[10px] font-semibold text-muted-foreground select-none" style={{ writingMode: "vertical-rl", transform: "rotate(180deg)" }}>
                  AI Process
                </span>
              </div>
              <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            </div>
          )}
        </div>
      </div>

      {/* Backdrop */}
      {personaOpen && <div className="fixed inset-0 z-40" onClick={() => setPersonaOpen(false)} />}
    </div>
  );
}
