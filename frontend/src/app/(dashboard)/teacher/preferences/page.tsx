"use client";

import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { useAuth } from "@/context/AuthContext";
import {
  ApiError,
  createResource,
  listResource,
  updateResource,
} from "@/utils/api";
import { ErrorBanner, PageHeader, Spinner } from "@/components/ui";
import type { ResourceRow } from "@/types/api";

const PERIODS = ["Morning", "Afternoon", "Evening", "Any"];

interface PreferenceForm {
  preferred_period: string;
  max_daily_hours: string;
  avoid_consecutive_classes: boolean;
  prefer_consecutive_classes: boolean;
  notes: string;
}

const EMPTY_FORM: PreferenceForm = {
  preferred_period: "Any",
  max_daily_hours: "",
  avoid_consecutive_classes: false,
  prefer_consecutive_classes: false,
  notes: "",
};

export default function TeacherPreferencesPage() {
  const { user } = useAuth();
  const [recordId, setRecordId] = useState<number | null>(null);
  const [form, setForm] = useState<PreferenceForm>(EMPTY_FORM);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    if (!user?.teacher_id) {
      setLoading(false);
      setError("Your account is not linked to a teacher profile. Contact an administrator.");
      return;
    }

    const controller = new AbortController();

    listResource<ResourceRow>("teacher-preferences", { teacher_id: user.teacher_id })
      .then((records) => {
        const existing = records[0];
        if (!existing) return;

        setRecordId(Number(existing.id));
        setForm({
          preferred_period: String(existing.preferred_period ?? "Any"),
          max_daily_hours: existing.max_daily_hours ? String(existing.max_daily_hours) : "",
          avoid_consecutive_classes: Boolean(existing.avoid_consecutive_classes),
          prefer_consecutive_classes: Boolean(existing.prefer_consecutive_classes),
          notes: String(existing.notes ?? ""),
        });
      })
      .catch((caught) => {
        if (controller.signal.aborted) return;
        setError(caught instanceof ApiError ? caught.message : "Could not load your preferences.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
  }, [user?.teacher_id]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setSuccess(null);

    if (!user?.teacher_id) return;

    if (form.avoid_consecutive_classes && form.prefer_consecutive_classes) {
      setError("Choose either 'avoid' or 'prefer' consecutive classes, not both.");
      return;
    }

    let maxDailyHours: number | null = null;

    if (form.max_daily_hours.trim() !== "") {
      const parsed = Number(form.max_daily_hours);
      if (!Number.isInteger(parsed) || parsed < 1 || parsed > 24) {
        setError("Max daily hours must be a whole number between 1 and 24.");
        return;
      }
      maxDailyHours = parsed;
    }

    const payload = {
      teacher_id: user.teacher_id,
      preferred_period: form.preferred_period,
      max_daily_hours: maxDailyHours,
      avoid_consecutive_classes: form.avoid_consecutive_classes,
      prefer_consecutive_classes: form.prefer_consecutive_classes,
      notes: form.notes.trim() === "" ? null : form.notes.trim(),
    };

    setSaving(true);

    try {
      if (recordId !== null) {
        const updated = await updateResource<ResourceRow>("teacher-preferences", recordId, payload);
        setRecordId(Number(updated.id));
        setSuccess("Your preferences were updated.");
      } else {
        const created = await createResource<ResourceRow>("teacher-preferences", payload);
        setRecordId(Number(created.id));
        setSuccess("Your preferences were saved.");
      }
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "Could not save your preferences.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <PageHeader
        title="My teaching preferences"
        subtitle="Tell the scheduler when you prefer to teach. Only you and admins can see these preferences."
      />

      {loading ? (
        <Spinner label="Loading preferences…" />
      ) : (
        <div className="card" style={{ maxWidth: 760 }}>
          <div className="card-header">
            <div>
              <div className="card-title">{recordId !== null ? "Edit preference" : "Create preference"}</div>
              <div className="card-subtitle">One preference record per teacher</div>
            </div>
          </div>
          <div className="card-body">
            {error ? <ErrorBanner message={error} /> : null}
            {success ? (
              <div
                style={{
                  background: "var(--success-soft)",
                  border: "1px solid #a7f3d0",
                  color: "var(--success)",
                  borderRadius: 9,
                  padding: "10px 12px",
                  marginBottom: 16,
                }}
                role="status"
              >
                {success}
              </div>
            ) : null}

            <form className="stack" onSubmit={handleSubmit} noValidate>
              <div className="form-grid">
                <div className="field">
                  <label htmlFor="preferred_period">Preferred period</label>
                  <select
                    id="preferred_period"
                    value={form.preferred_period}
                    onChange={(event) => setForm((current) => ({ ...current, preferred_period: event.target.value }))}
                  >
                    {PERIODS.map((period) => (
                      <option key={period} value={period}>
                        {period}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="field">
                  <label htmlFor="max_daily_hours">Max daily teaching hours</label>
                  <input
                    id="max_daily_hours"
                    type="number"
                    min={1}
                    max={24}
                    step={1}
                    placeholder="No limit"
                    value={form.max_daily_hours}
                    onChange={(event) => setForm((current) => ({ ...current, max_daily_hours: event.target.value }))}
                  />
                </div>

                <div className="field-check">
                  <input
                    id="avoid_consecutive_classes"
                    type="checkbox"
                    checked={form.avoid_consecutive_classes}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        avoid_consecutive_classes: event.target.checked,
                        prefer_consecutive_classes: event.target.checked ? false : current.prefer_consecutive_classes,
                      }))
                    }
                  />
                  <label htmlFor="avoid_consecutive_classes" style={{ margin: 0 }}>
                    Avoid consecutive classes
                  </label>
                </div>

                <div className="field-check">
                  <input
                    id="prefer_consecutive_classes"
                    type="checkbox"
                    checked={form.prefer_consecutive_classes}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        prefer_consecutive_classes: event.target.checked,
                        avoid_consecutive_classes: event.target.checked ? false : current.avoid_consecutive_classes,
                      }))
                    }
                  />
                  <label htmlFor="prefer_consecutive_classes" style={{ margin: 0 }}>
                    Prefer consecutive classes
                  </label>
                </div>

                <div className="field full">
                  <label htmlFor="notes">Notes for the scheduler</label>
                  <textarea
                    id="notes"
                    maxLength={500}
                    placeholder="Example: Prefer morning lectures on Monday and Wednesday."
                    value={form.notes}
                    onChange={(event) => setForm((current) => ({ ...current, notes: event.target.value }))}
                  />
                  <span style={{ fontSize: 12, color: "var(--muted)" }}>{form.notes.length}/500</span>
                </div>
              </div>

              <div style={{ display: "flex", gap: 10 }}>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={saving || !user?.teacher_id}
                >
                  {saving ? "Saving…" : recordId !== null ? "Save changes" : "Save preferences"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
