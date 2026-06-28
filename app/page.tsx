"use client"

import { Calendar, ClipboardList, Menu, PenLine, Sparkles } from "lucide-react"
import { useEffect, useRef, useState } from "react"

const API_BASE = "http://localhost:8001"

const DEPARTMENTS = [
  "Personalmanagement",
  "IT",
]

type Mode = "start" | "new" | "review"

type Role = {
  id: number
  name: string
  department: string
  description: string
}

type Employee = {
  id: number
  first_name: string
  last_name: string
  department: string
  role: string
  employment_type: string
  working_model: string
  start_date: string
  manager: string
  job_title?: string
  onboarding_package?: string
  current_skills?: string
  competency_gaps?: string
}

type Competency = {
  id: number
  name: string
  description: string
  category: string
}

type TrainingRecommendation = {
  training_id: number
  title: string
  description: string
  duration_minutes: number
  priority: string
  recommended_week?: number
  booking_status: "available" | "not_purchased"
  cornerstone_status: string
  source: string
  reason: string
  already_completed?: boolean
  transcript_status?: string
  competency: {
    id: number
    name: string
    description?: string
  }
}

type WeeklyTask = {
  week: number
  date: string
  title: string
  description: string
  owner: string
  training_id?: number
}

type GeneratedPlan = {
  plan_id: number
  employee: Employee
  role_profile: {
    id: number
    name: string
    department: string
    description: string
  }
  required_competencies: Competency[]
  mandatory_trainings: TrainingRecommendation[]
  optional_trainings: TrainingRecommendation[]
  purchase_recommendations: TrainingRecommendation[]
  skipped_due_to_existing_skills?: TrainingRecommendation[]
  missing_competencies: Competency[]
  four_week_plan: WeeklyTask[]
  review: {
    status: string
    warnings: string[]
    manual_hr_review_required: boolean
    governance_note: string
  }
  manual_hr_review_required: boolean
  document?: {
    title: string
    summary: string
    sections: string[]
  }
}

type NewEmployeeFormState = {
  first_name: string
  last_name: string
  department: string
  role: string
  job_title: string
  employment_type: string
  working_model: string
  start_date: string
  manager: string
  onboarding_package: string
  current_skills: string
  competency_gaps: string
}

type ReviewMark = {
  mark_id: number
  employee_id?: number | null
  employee_name: string
  department: string
  role: string
  note: string
  created_at: string
}

type TrainingReviewGroup = {
  training_id: number
  title: string
  description: string
  provider: string
  duration_minutes: number
  booking_status: string
  source: string
  marks: ReviewMark[]
}

export default function Home() {
  const [mode, setMode] = useState<Mode>("start")
  const [roles, setRoles] = useState<Role[]>([])
  const [loadError, setLoadError] = useState("")

  useEffect(() => {
    fetch(`${API_BASE}/roles`)
      .then((response) => response.ok ? response.json() : Promise.reject(new Error("Rollen konnten nicht geladen werden")))
      .then((data) => setRoles(data.roles || []))
      .catch((error) => setLoadError(error instanceof Error ? error.message : "Backend nicht erreichbar"))
  }, [])

  return (
    <main className="lechler-app min-h-screen bg-background text-foreground">
      <LechlerGlobalStyles />
      <aside className="lechler-sidebar" aria-label="Lechler AI Navigation">
        <Menu size={22} />
        <PenLine size={20} />
        <ClipboardList size={20} />
      </aside>

      <div className="lechler-shell">
        <header className={mode === "start" ? "lechler-hero px-5" : "px-5 pt-8 md:px-8"}>
          <div className="lechler-logo">LECHLER AI</div>
          <div className={mode === "start" ? "mt-8 flex items-center justify-center gap-8" : "mt-5 flex items-center justify-start gap-4"}>
            <div className="lechler-bot" aria-hidden="true">☻</div>
            <div className={mode === "start" ? "lechler-greeting" : "text-2xl font-semibold text-white md:text-3xl"}>
              Mahlzeit Milena! Wie kann ich helfen?
            </div>
          </div>
          <p className="mt-5 max-w-3xl text-center text-sm text-muted">
            Rollenbasierte Empfehlungen aus dem simulierten Cornerstone-Katalog. Die finale Freigabe bleibt beim HR-Mitarbeitenden.
          </p>
        </header>

        <div className="mx-auto max-w-6xl px-5 pb-10 md:px-8">
          {loadError && <Notice tone="warning" text={loadError} />}

          {mode === "start" && <StartPage onSelect={setMode} />}
          {mode === "new" && <NewEmployeeForm roles={roles} onBack={() => setMode("start")} />}
          {mode === "review" && <TrainingReviewInbox onBack={() => setMode("start")} />}
        </div>
      </div>
    </main>
  )
}

function LechlerGlobalStyles() {
  return (
    <style>{`
      :root {
        --background: #090a13 !important;
        --foreground: #eef3ff !important;
        --card: #17182a !important;
        --card-foreground: #eef3ff !important;
        --primary: #76c7ff !important;
        --primary-foreground: #06101c !important;
        --muted: #202235 !important;
        --muted-foreground: #99a2b8 !important;
        --border: rgb(116 143 190 / 24%) !important;
        --input: rgb(116 143 190 / 24%) !important;
      }

      html,
      body {
        background: #090a13 !important;
        color: #eef3ff !important;
      }

      .lechler-app {
        position: relative;
        min-height: 100vh;
        overflow-x: hidden;
        background:
          radial-gradient(circle at 50% 18%, rgb(34 87 145 / 22%), transparent 34rem),
          radial-gradient(circle at 82% 82%, rgb(41 80 130 / 18%), transparent 28rem),
          #090a13 !important;
        color: #eef3ff !important;
      }

      .lechler-app::before {
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        content: "";
        opacity: 0.62;
        background:
          linear-gradient(116deg, transparent 0 24%, rgb(42 115 185 / 13%) 24.2% 24.45%, transparent 24.7% 100%),
          linear-gradient(28deg, transparent 0 36%, rgb(42 115 185 / 12%) 36.15% 36.35%, transparent 36.6% 100%),
          linear-gradient(154deg, transparent 0 56%, rgb(42 115 185 / 10%) 56.15% 56.35%, transparent 56.6% 100%),
          radial-gradient(circle at 13% 84%, rgb(76 160 255 / 45%) 0 2px, transparent 3px),
          radial-gradient(circle at 34% 19%, rgb(76 160 255 / 38%) 0 2px, transparent 3px),
          radial-gradient(circle at 67% 52%, rgb(76 160 255 / 42%) 0 2px, transparent 3px),
          radial-gradient(circle at 83% 72%, rgb(76 160 255 / 26%) 0 2px, transparent 3px);
      }

      .lechler-app::after {
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        content: "";
        background-image:
          linear-gradient(rgb(68 111 165 / 5%) 1px, transparent 1px),
          linear-gradient(90deg, rgb(68 111 165 / 5%) 1px, transparent 1px);
        background-size: 86px 86px;
        mask-image: radial-gradient(circle at 50% 40%, black, transparent 78%);
      }

      .lechler-sidebar {
        position: fixed;
        inset: 0 auto 0 0;
        z-index: 20;
        display: flex;
        width: 50px;
        flex-direction: column;
        align-items: center;
        gap: 26px;
        border-right: 1px solid rgb(116 143 190 / 20%);
        background: rgb(19 19 41 / 92%);
        padding-top: 22px;
        color: rgb(210 220 242 / 74%);
        box-shadow: 18px 0 44px rgb(0 0 0 / 18%);
      }

      .lechler-shell {
        position: relative;
        z-index: 1;
        margin-left: 50px;
      }

      .lechler-hero {
        min-height: 340px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
      }

      .lechler-logo {
        letter-spacing: 0.08em;
        font-weight: 800;
        font-size: clamp(3rem, 9vw, 8rem);
        line-height: 0.95;
        color: transparent;
        -webkit-text-stroke: 1px rgb(85 166 255 / 58%);
        text-shadow: 0 0 20px rgb(66 145 230 / 28%), 0 0 46px rgb(66 145 230 / 18%);
      }

      .lechler-greeting {
        margin-top: 34px;
        font-size: clamp(2rem, 4vw, 3.1rem);
        font-weight: 750;
        color: #f3f6ff;
        text-shadow: 0 0 20px rgb(255 255 255 / 10%);
      }

      .lechler-bot {
        display: grid;
        width: 88px;
        height: 88px;
        place-items: center;
        border: 1px solid rgb(117 199 255 / 52%);
        border-radius: 999px;
        background:
          radial-gradient(circle at 50% 36%, rgb(184 237 255 / 92%), rgb(53 165 229 / 70%) 42%, rgb(18 24 42 / 90%) 72%);
        box-shadow: 0 0 25px rgb(86 189 255 / 36%), 0 18px 42px rgb(0 0 0 / 32%);
        font-size: 2.45rem;
      }

      .lechler-panel {
        border: 1px solid rgb(116 143 190 / 24%) !important;
        background: rgb(24 25 45 / 86%) !important;
        box-shadow: inset 0 1px 0 rgb(255 255 255 / 5%), 0 22px 70px rgb(0 0 0 / 32%);
        backdrop-filter: blur(18px);
      }

      .lechler-card {
        border: 1px solid rgb(116 143 190 / 24%) !important;
        background: linear-gradient(180deg, rgb(30 32 54 / 88%), rgb(21 23 39 / 88%)) !important;
        box-shadow: 0 18px 55px rgb(0 0 0 / 26%);
      }

      .lechler-glow-button {
        box-shadow: 0 0 24px rgb(118 199 255 / 22%);
      }

      .text-muted {
        color: #99a2b8 !important;
      }

      input,
      select,
      textarea {
        background-color: rgb(22 24 42 / 82%) !important;
        border-color: rgb(116 143 190 / 26%) !important;
        color: #eef3ff !important;
      }

      input::placeholder,
      textarea::placeholder {
        color: rgb(180 188 210 / 58%) !important;
      }

      @media (max-width: 760px) {
        .lechler-sidebar {
          display: none;
        }

        .lechler-shell {
          margin-left: 0;
        }

        .lechler-hero {
          min-height: 260px;
        }
      }
    `}</style>
  )
}

function StartPage({ onSelect }: { onSelect: (mode: Mode) => void }) {
  return (
    <section className="lechler-panel mx-auto max-w-5xl rounded-[1.45rem] p-4 md:p-5">
      <div className="mb-4 flex items-center gap-3 px-2 text-sm text-muted">
        <Sparkles size={18} className="text-primary" />
        <span>Wähle einen Workflow für HR Learning Onboarding</span>
      </div>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
      <button onClick={() => onSelect("new")} className="lechler-card rounded-[1.2rem] p-6 text-left transition hover:border-primary/70 hover:shadow-[0_0_35px_rgb(118_199_255_/_16%)]">
        <div className="mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-primary/15 text-primary">
          <PenLine size={22} />
        </div>
        <div className="text-lg font-semibold text-white">Neuen Mitarbeitenden anlegen</div>
        <p className="mt-2 text-sm text-muted">HR-Daten erfassen und einen rollenbasierten Onboarding- und Weiterbildungsplan erstellen.</p>
      </button>
      <button onClick={() => onSelect("review")} className="lechler-card rounded-[1.2rem] p-6 text-left transition hover:border-primary/70 hover:shadow-[0_0_35px_rgb(118_199_255_/_16%)]">
        <div className="mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-primary/15 text-primary">
          <ClipboardList size={22} />
        </div>
        <div className="text-lg font-semibold text-white">Zur Prüfung vorgemerkte Schulungen</div>
        <p className="mt-2 text-sm text-muted">Alle Kauf- und Review-Vormerkungen mit den betroffenen Mitarbeitenden anzeigen.</p>
      </button>
      </div>
      <p className="mt-4 text-center text-xs text-muted">KI kann Fehler machen. Bitte überprüfe wichtige Informationen.</p>
    </section>
  )
}

function TrainingReviewInbox({ onBack }: { onBack: () => void }) {
  const [groups, setGroups] = useState<TrainingReviewGroup[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    let cancelled = false

    async function loadReviewMarks() {
      setLoading(true)
      setError("")
      try {
        const response = await fetch(`${API_BASE}/training-review-marks`)
        if (!response.ok) throw new Error("Vormerkungen konnten nicht geladen werden")
        const data = await response.json()
        if (!cancelled) setGroups(data.review_marks || [])
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Vormerkungen konnten nicht geladen werden")
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    loadReviewMarks()
    return () => {
      cancelled = true
    }
  }, [])

  return (
    <div className="space-y-6">
      <button onClick={onBack} className="rounded-xl border px-3 py-2 text-sm text-muted hover:border-primary/60 hover:text-white">Zurück</button>

      <section className="lechler-panel rounded-[1.35rem] p-5">
        <div className="flex flex-col gap-2 md:flex-row md:items-start md:justify-between">
          <div>
            <h2 className="text-xl font-semibold">Zur Prüfung vorgemerkte Schulungen</h2>
            <p className="mt-1 text-sm text-muted">
              Übersicht, welche Schulungen HR prüfen soll und welche Mitarbeitenden dafür ausgewählt wurden.
            </p>
          </div>
          <span className="w-fit rounded-xl border border-primary/30 bg-primary/10 px-3 py-1 text-xs text-primary">
            {groups.reduce((sum, group) => sum + group.marks.length, 0)} Vormerkungen
          </span>
        </div>
      </section>

      {error && <Notice tone="warning" text={error} />}
      {loading && <section className="lechler-panel rounded-[1.35rem] p-5 text-sm text-muted">Vormerkungen werden geladen ...</section>}
      {!loading && groups.length === 0 && (
        <section className="lechler-panel rounded-[1.35rem] p-5 text-sm text-muted">
          Noch keine Schulungen zur Prüfung vorgemerkt.
        </section>
      )}

      {!loading && groups.map((group) => (
        <section key={group.training_id} className="lechler-panel rounded-[1.35rem] p-5">
          <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
            <div>
              <h3 className="text-lg font-semibold">{group.title}</h3>
              <p className="mt-1 text-sm text-muted">{group.description}</p>
              <div className="mt-3 grid grid-cols-1 gap-2 text-sm md:grid-cols-2">
                <Info label="Status" value={group.booking_status === "not_purchased" ? "Nicht gebucht" : group.booking_status} />
                <Info label="Dauer" value={`${group.duration_minutes} Min.`} />
              </div>
            </div>
            <span className="w-fit rounded-xl bg-muted px-3 py-1 text-sm">{group.marks.length} Personen</span>
          </div>

          <div className="mt-4 divide-y rounded-xl border border-border/70">
            {group.marks.map((mark) => (
              <div key={mark.mark_id} className="grid grid-cols-1 gap-3 px-4 py-3 text-sm md:grid-cols-[1.2fr_1fr_1fr_1.6fr]">
                <Info label="Mitarbeitender" value={mark.employee_name} />
                <Info label="Rolle" value={mark.role} />
                <Info label="Abteilung" value={mark.department} />
                <Info label="Notiz" value={mark.note} />
              </div>
            ))}
          </div>
        </section>
      ))}
    </div>
  )
}

function NewEmployeeForm({ roles, onBack }: { roles: Role[]; onBack: () => void }) {
  const [form, setForm] = useState<NewEmployeeFormState>({
    first_name: "",
    last_name: "",
    department: "",
    role: "",
    job_title: "",
    employment_type: "Vollzeit",
    working_model: "Hybrid",
    start_date: "",
    manager: "",
    onboarding_package: "",
    current_skills: "",
    competency_gaps: "",
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [plan, setPlan] = useState<GeneratedPlan | null>(null)

  function update<K extends keyof NewEmployeeFormState>(key: K, value: NewEmployeeFormState[K]) {
    setForm((state) => ({ ...state, [key]: value }))
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError("")
    setPlan(null)

    try {
      const response = await fetch(`${API_BASE}/onboarding-plan/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      })
      if (!response.ok) {
        const data = await response.json()
        throw new Error(readApiError(data, "Plan konnte nicht erstellt werden"))
      }
      setPlan(await response.json())
    } catch (err) {
      setError(err instanceof Error ? err.message : "Plan konnte nicht erstellt werden")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <button onClick={onBack} className="rounded-xl border px-3 py-2 text-sm text-muted hover:border-primary/60 hover:text-white">Zurück</button>

      <form onSubmit={submit} className="lechler-panel space-y-5 rounded-[1.35rem] p-5">
        <div>
          <h2 className="text-xl font-semibold">Neuen Mitarbeitenden anlegen</h2>
          <p className="text-sm text-muted">Die Empfehlungen werden erst nach HR-Prüfung verbindlich.</p>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <Field label="Vorname" value={form.first_name} onChange={(value) => update("first_name", value)} required />
          <Field label="Nachname" value={form.last_name} onChange={(value) => update("last_name", value)} required />
          <label className="block text-sm">
            <span className="mb-1 block font-medium">Abteilung</span>
            <select required value={form.department} onChange={(event) => update("department", event.target.value)} className="w-full rounded-xl border bg-background px-3 py-2">
              <option value="">Abteilung auswählen</option>
              {DEPARTMENTS.map((department) => <option key={department} value={department}>{department}</option>)}
            </select>
          </label>
          <label className="block text-sm">
            <span className="mb-1 block font-medium">Rolle / Funktion</span>
            <select required value={form.role} onChange={(event) => update("role", event.target.value)} className="w-full rounded-xl border bg-background px-3 py-2">
              <option value="">Rolle auswählen</option>
              {roles.map((role) => <option key={role.id} value={role.name}>{role.name}</option>)}
            </select>
          </label>
          <DateInput value={form.start_date} onChange={(value) => update("start_date", value)} />
          <Field label="Führungskraft / Ansprechpartner" value={form.manager} onChange={(value) => update("manager", value)} required />
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <label className="block text-sm">
            <span className="mb-1 block font-medium">Vorhandene Fähigkeiten</span>
            <textarea
              value={form.current_skills}
              onChange={(event) => update("current_skills", event.target.value)}
              className="min-h-24 w-full rounded-xl border px-3 py-2"
              placeholder="z.B. SAP-Kenntnisse vorhanden, Erfahrung mit Teamkommunikation."
            />
          </label>
          <label className="block text-sm">
            <span className="mb-1 block font-medium">Kompetenzlücken</span>
            <textarea
              value={form.competency_gaps}
              onChange={(event) => update("competency_gaps", event.target.value)}
              className="min-h-24 w-full rounded-xl border px-3 py-2"
              placeholder="z.B. KI-Tools, Führung, IT-Sicherheit."
            />
          </label>
        </div>

        <button disabled={loading} className="lechler-glow-button rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-primary-foreground disabled:opacity-50">
          {loading ? "KI-Agent erstellt Onboarding- und Weiterbildungsplan ..." : "Plan erstellen"}
        </button>
      </form>

      {error && <Notice tone="warning" text={error} />}
      {plan && <OnboardingPlanResult plan={plan} />}
    </div>
  )
}

function OnboardingPlanResult({ plan }: { plan: GeneratedPlan }) {
  const allTrainings = [...plan.mandatory_trainings, ...plan.optional_trainings]

  return (
    <div className="space-y-6">
      <section className="lechler-panel rounded-[1.35rem] p-5">
        <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
          <div>
            <h2 className="text-2xl font-semibold">{plan.document?.title || "HR-Onboarding-Plan"}</h2>
            <p className="mt-2 text-sm text-muted">{plan.document?.summary}</p>
          </div>
          <span className="rounded-xl bg-muted px-3 py-1 text-sm">Plan #{plan.plan_id}</span>
        </div>
      </section>

      <EmployeeOverview employee={plan.employee} />
      <RoleCompetencyProfile competencies={plan.required_competencies} roleName={plan.role_profile.name} />

      <section className="lechler-panel rounded-[1.35rem] p-5">
        <h3 className="text-lg font-semibold">Empfohlene Schulungen</h3>
        {allTrainings.length === 0 ? (
          <p className="mt-3 text-sm text-muted">Keine zusätzlichen Schulungen empfohlen.</p>
        ) : (
          <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
            {allTrainings.map((training) => (
              <TrainingRecommendationCard key={training.training_id} employeeId={plan.employee.id} training={training} />
            ))}
          </div>
        )}
      </section>

      <SkippedTrainingSection employeeId={plan.employee.id} trainings={plan.skipped_due_to_existing_skills || []} />

      <WeeklyOnboardingPlan tasks={plan.four_week_plan} />
      <ReviewResultPanel review={plan.review} missingCompetencies={plan.missing_competencies} />
      <PurchaseRecommendationsSection employeeId={plan.employee.id} trainings={plan.purchase_recommendations || []} />
    </div>
  )
}

function SkippedTrainingSection({ employeeId, trainings }: { employeeId: number; trainings: TrainingRecommendation[] }) {
  if (trainings.length === 0) return null

  return (
    <section className="lechler-panel rounded-[1.35rem] p-5">
      <h3 className="text-lg font-semibold">Durch vorhandene Skills nicht erneut empfohlen</h3>
      <p className="mt-1 text-sm text-muted">
        Der KI-Agent schlägt diese Schulungen nicht erneut vor. HR kann sie bei Bedarf trotzdem einladen.
      </p>
      <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
        {trainings.map((training) => (
          <SkippedTrainingCard key={training.training_id} employeeId={employeeId} training={training} />
        ))}
      </div>
    </section>
  )
}

function SkippedTrainingCard({ employeeId, training }: { employeeId: number; training: TrainingRecommendation }) {
  const [message, setMessage] = useState("")
  const isAvailable = training.booking_status === "available"

  async function inviteAnyway() {
    const response = await fetch(`${API_BASE}/employees/${employeeId}/trainings/${training.training_id}/invite`, { method: "POST" })
    const data = await response.json()
    setMessage(data.message || "Einladung wurde trotz vorhandener Skills simuliert versendet.")
  }

  return (
    <article className="lechler-card rounded-[1.2rem] p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h4 className="font-semibold">{training.title}</h4>
          <p className="mt-1 text-sm text-muted">{training.description}</p>
        </div>
        <TrainingStatusBadge status={training.booking_status} />
      </div>
      <p className="mt-3 text-sm"><span className="font-medium">Begründung:</span> {training.reason}</p>
      {isAvailable ? (
        <button onClick={inviteAnyway} className="lechler-glow-button mt-4 rounded-xl bg-primary px-4 py-2 text-sm text-primary-foreground">
          Trotzdem Einladung senden
        </button>
      ) : (
        <Notice tone="warning" text="Diese Schulung ist nicht im gebuchten Angebot. HR kann sie im Abschnitt der noch nicht gekauften Schulungen zur Prüfung vormerken." />
      )}
      {message && <div className="mt-3 text-sm text-emerald-700">{message}</div>}
    </article>
  )
}

function PurchaseRecommendationsSection({ employeeId, trainings }: { employeeId: number; trainings: TrainingRecommendation[] }) {
  if (trainings.length === 0) return null

  return (
    <section className="lechler-panel rounded-[1.35rem] p-5">
      <div className="flex flex-col gap-2 md:flex-row md:items-start md:justify-between">
        <div>
          <h3 className="text-lg font-semibold">Noch nicht verfügbare Schulungen</h3>
          <p className="mt-1 text-sm text-muted">
            Diese Empfehlungen stammen aus der Cornerstone-MCP-Anbindung, sind aber aktuell nicht buchbar oder noch nicht im gebuchten Angebot enthalten.
          </p>
        </div>
        <span className="w-fit rounded-xl border border-primary/30 bg-primary/10 px-3 py-1 text-xs text-primary">
          HR-Prüfung
        </span>
      </div>
      <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
        {trainings.map((training) => (
          <TrainingRecommendationCard key={training.training_id} employeeId={employeeId} training={training} />
        ))}
      </div>
    </section>
  )
}

function EmployeeOverview({ employee }: { employee: Employee }) {
  return (
    <section className="lechler-panel rounded-[1.35rem] p-5">
      <h3 className="text-lg font-semibold">Mitarbeiterübersicht</h3>
      <div className="mt-4 grid grid-cols-1 gap-3 text-sm md:grid-cols-3">
        <Info label="Name" value={`${employee.first_name} ${employee.last_name}`} />
        <Info label="Rolle" value={employee.role} />
        <Info label="Abteilung" value={employee.department} />
        <Info label="Startdatum" value={employee.start_date} />
        <Info label="Führungskraft" value={employee.manager} />
        <Info label="Vorhandene Fähigkeiten" value={employee.current_skills || "-"} />
        <Info label="Kompetenzlücken" value={employee.competency_gaps || "-"} />
      </div>
    </section>
  )
}

function RoleCompetencyProfile({ competencies, roleName }: { competencies: Competency[]; roleName: string }) {
  return (
    <section className="lechler-panel rounded-[1.35rem] p-5">
      <h3 className="text-lg font-semibold">Rollen- und Kompetenzprofil</h3>
      <p className="mt-1 text-sm text-muted">{roleName}</p>
      <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
        {competencies.map((competency) => (
          <div key={competency.id} className="lechler-card rounded-xl p-3">
            <div>
              <div className="font-medium">{competency.name}</div>
              <p className="mt-1 text-sm text-muted">{competency.description}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

function TrainingRecommendationCard({ employeeId, training, onAction }: { employeeId: number; training: TrainingRecommendation; onAction?: () => void }) {
  const [message, setMessage] = useState("")
  const isAvailable = training.booking_status === "available"

  async function invite() {
    const response = await fetch(`${API_BASE}/employees/${employeeId}/trainings/${training.training_id}/invite`, { method: "POST" })
    const data = await response.json()
    setMessage(data.message || "Einladung wurde simuliert versendet.")
    onAction?.()
  }

  async function markForReview() {
    const response = await fetch(`${API_BASE}/trainings/${training.training_id}/mark-for-review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ employee_id: employeeId }),
    })
    const data = await response.json()
    setMessage(data.message || "Schulung wurde zur HR-Prüfung vorgemerkt.")
    onAction?.()
  }

  return (
    <article className="lechler-card rounded-[1.2rem] p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h4 className="font-semibold">{training.title}</h4>
          <p className="mt-1 text-sm text-muted">{training.description}</p>
        </div>
        <TrainingStatusBadge status={training.booking_status} />
      </div>
      <div className="mt-3 grid grid-cols-1 gap-2 text-sm md:grid-cols-2">
        <Info label="Kompetenz" value={training.competency.name} />
        <Info label="Priorität" value={training.priority} />
        <Info label="Empfohlene Woche" value={training.recommended_week ? `Woche ${training.recommended_week}` : "Nach HR-Prüfung"} />
      </div>
      <p className="mt-3 text-sm"><span className="font-medium">Begründung:</span> {training.reason}</p>

      {training.already_completed ? (
        <Notice tone="success" text="Diese Schulung ist bereits abgeschlossen." />
      ) : isAvailable ? (
        <button onClick={invite} className="lechler-glow-button mt-4 rounded-xl bg-primary px-4 py-2 text-sm text-primary-foreground">Einladung senden</button>
      ) : (
        <div className="mt-4 space-y-3">
          <Notice tone="warning" text="Diese Schulung ist aktuell nicht im gebuchten Cornerstone-Angebot verfügbar. HR kann prüfen, ob diese Schulung gebucht werden sollte." />
          <button onClick={markForReview} className="rounded-xl border px-4 py-2 text-sm hover:bg-muted">Zur Prüfung vormerken</button>
        </div>
      )}
      {message && <div className="mt-3 text-sm text-emerald-700">{message}</div>}
    </article>
  )
}

function TrainingStatusBadge({ status }: { status: string }) {
  const label = status === "available" ? "Verfügbar" : "Nicht gebucht"
  const className = status === "available"
    ? "bg-emerald-100 text-emerald-800"
    : "bg-amber-100 text-amber-800"
  return <span className={`whitespace-nowrap rounded px-2 py-1 text-xs ${className}`}>{label}</span>
}

function WeeklyOnboardingPlan({ tasks }: { tasks: WeeklyTask[] }) {
  const weeks = [1, 2, 3, 4]
  return (
    <section className="lechler-panel rounded-[1.35rem] p-5">
      <h3 className="text-lg font-semibold">Onboarding-Plan</h3>
      <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
        {weeks.map((week) => (
          <div key={week} className="lechler-card rounded-xl p-4">
            <h4 className="font-semibold">Woche {week}</h4>
            <div className="mt-3 space-y-3">
              {tasks.filter((task) => task.week === week).map((task) => (
                <div key={`${task.week}-${task.title}`} className="text-sm">
                  <div className="font-medium">{task.title}</div>
                  <div className="text-xs text-muted">{task.date} · {task.owner}</div>
                  <p className="mt-1 text-muted">{task.description}</p>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

function ReviewResultPanel({ review, missingCompetencies }: { review: GeneratedPlan["review"]; missingCompetencies: Competency[] }) {
  const generalWarnings = review.warnings.filter((warning) => !warning.includes("wurde keine passende Schulung im Katalog gefunden"))

  return (
    <section className="lechler-panel rounded-[1.35rem] p-5">
      <h3 className="text-lg font-semibold">Review-Ergebnis</h3>
      <div className="mt-4 grid grid-cols-1 gap-3 text-sm md:grid-cols-2">
        <Info label="Kataloglücken" value={missingCompetencies.length ? `${missingCompetencies.length} zur HR-Prüfung` : "Keine"} />
        <Info label="Warnungen" value={review.warnings.length ? `${review.warnings.length}` : "Keine"} />
        <Info label="Manuelle HR-Prüfung" value={review.manual_hr_review_required ? "Erforderlich" : "Nicht erforderlich"} />
      </div>
      {missingCompetencies.length > 0 && (
        <div className="mt-4 space-y-2">
          {missingCompetencies.map((competency) => (
            <Notice
              key={competency.id}
              tone="warning"
              text={`Für die Kompetenz '${competency.name}' wurde keine passende Schulung im Katalog gefunden. Eine manuelle Prüfung durch HR ist erforderlich.`}
            />
          ))}
        </div>
      )}
      {generalWarnings.length > 0 && (
        <div className="mt-4 space-y-2">
          {generalWarnings.map((warning) => <Notice key={warning} tone="warning" text={warning} />)}
        </div>
      )}
      <p className="mt-4 text-sm text-muted">{review.governance_note}</p>
    </section>
  )
}

function Field({ label, value, onChange, type = "text", required = false }: { label: string; value: string; onChange: (value: string) => void; type?: string; required?: boolean }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block font-medium">{label}</span>
      <input required={required} type={type} value={value} onChange={(event) => onChange(event.target.value)} className="w-full rounded-xl border px-3 py-2" />
    </label>
  )
}

function DateInput({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  const [day, setDay] = useState("")
  const [month, setMonth] = useState("")
  const [year, setYear] = useState("")
  const calendarInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value)
    if (!match) return
    setYear(match[1])
    setMonth(match[2])
    setDay(match[3])
  }, [value])

  function updateParts(nextDay: string, nextMonth: string, nextYear: string) {
    const cleanDay = onlyDigits(nextDay).slice(0, 2)
    const cleanMonth = onlyDigits(nextMonth).slice(0, 2)
    const cleanYear = onlyDigits(nextYear).slice(0, 4)

    setDay(cleanDay)
    setMonth(cleanMonth)
    setYear(cleanYear)

    if (cleanDay.length === 2 && cleanMonth.length === 2 && cleanYear.length === 4) {
      onChange(`${cleanYear}-${cleanMonth}-${cleanDay}`)
    } else {
      onChange("")
    }
  }

  function selectDate(nextValue: string) {
    onChange(nextValue)
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(nextValue)
    if (match) {
      setYear(match[1])
      setMonth(match[2])
      setDay(match[3])
    }
  }

  function openCalendar() {
    const input = calendarInputRef.current
    if (!input) return
    if (typeof input.showPicker === "function") {
      input.showPicker()
    } else {
      input.click()
    }
  }

  return (
    <div className="text-sm">
      <span className="mb-1 block font-medium">Startdatum</span>
      <div className="grid grid-cols-[1fr_auto] gap-2">
        <div className="grid grid-cols-[64px_64px_1fr] gap-2">
          <input
            required
            inputMode="numeric"
            aria-label="Startdatum Tag"
            placeholder="TT"
            value={day}
            onChange={(event) => updateParts(event.target.value, month, year)}
            className="w-full rounded-xl border px-3 py-2 text-center"
          />
          <input
            required
            inputMode="numeric"
            aria-label="Startdatum Monat"
            placeholder="MM"
            value={month}
            onChange={(event) => updateParts(day, event.target.value, year)}
            className="w-full rounded-xl border px-3 py-2 text-center"
          />
          <input
            required
            inputMode="numeric"
            aria-label="Startdatum Jahr"
            placeholder="JJJJ"
            value={year}
            onChange={(event) => updateParts(day, month, event.target.value)}
            className="w-full rounded-xl border px-3 py-2 text-center"
          />
        </div>
        <div className="relative">
          <button
            type="button"
            aria-label="Startdatum im Kalender auswählen"
            title="Startdatum im Kalender auswählen"
            onClick={openCalendar}
            className="grid h-10 w-12 place-items-center rounded-xl border border-border bg-background text-primary transition hover:border-primary/70 hover:bg-primary/10"
          >
            <Calendar size={18} />
          </button>
          <input
            ref={calendarInputRef}
            aria-label="Startdatum auswählen"
            type="date"
            value={value}
            onChange={(event) => selectDate(event.target.value)}
            className="pointer-events-none absolute inset-0 h-10 w-12 opacity-0"
            tabIndex={-1}
          />
        </div>
      </div>
      <div className="mt-1 text-xs text-muted">Direkt eingeben als TT MM JJJJ oder rechts im Kalender auswählen.</div>
    </div>
  )
}

function onlyDigits(value: string): string {
  return value.replace(/\D/g, "")
}

function Info({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <div className="text-xs text-muted">{label}</div>
      <div className="font-medium">{value || "-"}</div>
    </div>
  )
}

function Notice({ tone, text }: { tone: "warning" | "success"; text: string }) {
  const className = tone === "success" ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-amber-200 bg-amber-50 text-amber-900"
  return <div className={`mt-3 rounded border px-3 py-2 text-sm ${className}`}>{text}</div>
}

function readApiError(data: unknown, fallback: string): string {
  if (!data || typeof data !== "object") return fallback
  const detail = (data as { detail?: unknown }).detail
  if (typeof detail === "string") return detail
  if (Array.isArray(detail)) {
    return detail.map((item) => {
      if (item && typeof item === "object" && "msg" in item) return String((item as { msg: unknown }).msg)
      return JSON.stringify(item)
    }).join(", ")
  }
  return fallback
}
