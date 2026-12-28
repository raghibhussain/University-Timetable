"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";

import {
  ApiError,
  createResource,
  deleteResource,
  listResource,
  updateResource,
} from "@/utils/api";
import type { ResourceKey } from "@/utils/endpoints";
import { dayName, formatDateTime, formatTime } from "@/utils/format";
import {
  Badge,
  EmptyState,
  ErrorBanner,
  Modal,
  PageHeader,
  Spinner,
  roleTone,
  statusTone,
} from "@/components/ui";
import type { ColumnDef, FieldDef, ResourceConfig } from "@/config/adminResources";
import type { ResourceRow } from "@/types/api";

type FormValues = Record<string, string | boolean>;

function optionValueKey(value: unknown): string {
  return String(value ?? "");
}

function renderCell(column: ColumnDef, row: ResourceRow) {
  const value = row[column.key];

  if (value === null || value === undefined || value === "") {
    return <span className="cell-muted">—</span>;
  }

  switch (column.format) {
    case "strong":
      return <span className="cell-strong">{String(value)}</span>;
    case "muted":
      return <span className="cell-muted">{String(value)}</span>;
    case "bool":
      return value ? <Badge tone="green">Yes</Badge> : <Badge>No</Badge>;
    case "role":
      return <Badge tone={roleTone(String(value))}>{String(value)}</Badge>;
    case "status":
      return <Badge tone={statusTone(String(value))}>{String(value)}</Badge>;
    case "badge":
      return <Badge tone="indigo">{String(value)}</Badge>;
    case "datetime":
      return <span className="cell-muted">{formatDateTime(String(value))}</span>;
    case "day": {
      const day = Number(value);
      return <span>{Number.isFinite(day) ? dayName(day) : String(value)}</span>;
    }
    case "time":
      return <span>{formatTime(String(value))}</span>;
    case "tags":
      return Array.isArray(value) ? (
        <span>{value.map(String).join(", ")}</span>
      ) : (
        <span>{String(value)}</span>
      );
    default:
      return <span>{String(value)}</span>;
  }
}

function initialFormValues(fields: FieldDef[], row: ResourceRow | null): FormValues {
  const values: FormValues = {};

  for (const field of fields) {
    if (row) {
      const raw = row[field.name];

      if (field.type === "checkbox") {
        values[field.name] = Boolean(raw);
      } else if (field.type === "time") {
        values[field.name] = raw ? String(raw).slice(0, 5) : "";
      } else {
        values[field.name] = raw === null || raw === undefined ? "" : String(raw);
      }
    } else if (field.type === "checkbox") {
      values[field.name] = Boolean(field.defaultValue ?? false);
    } else {
      values[field.name] = field.defaultValue !== undefined ? String(field.defaultValue) : "";
    }
  }

  return values;
}

function isFieldVisible(field: FieldDef, editing: boolean): boolean {
  if (editing && field.createOnly) return false;
  if (!editing && field.editOnly) return false;
  return true;
}

function isFieldRequired(field: FieldDef, editing: boolean): boolean {
  return editing ? Boolean(field.requiredOnEdit) : Boolean(field.requiredOnCreate);
}

/** Generic admin CRUD screen driven by src/config/adminResources.ts. */
export default function ResourceManager({ config }: { config: ResourceConfig }) {
  const resource: ResourceKey = config.resource;
  const [rows, setRows] = useState<ResourceRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [search, setSearch] = useState("");

  const [options, setOptions] = useState<Record<string, ResourceRow[]>>({});
  const [modalOpen, setModalOpen] = useState(false);
  const [editingRow, setEditingRow] = useState<ResourceRow | null>(null);
  const [formValues, setFormValues] = useState<FormValues>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const [deleteTarget, setDeleteTarget] = useState<ResourceRow | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const canCreate = config.allowCreate !== false && !config.readOnly;
  const canEdit = config.allowEdit !== false && !config.readOnly;
  const canDelete = config.allowDelete !== false && !config.readOnly;

  const loadRows = useCallback(async () => {
    setLoading(true);
    setLoadError(null);

    try {
      const data = await listResource<ResourceRow>(resource, { limit: 500 });
      setRows(data);
    } catch (error) {
      setLoadError(error instanceof ApiError ? error.message : "Could not load records.");
    } finally {
      setLoading(false);
    }
  }, [resource]);

  const loadOptions = useCallback(async () => {
    const needed = new Set<string>();

    for (const field of config.fields) {
      if (field.optionsResource) needed.add(field.optionsResource);
    }

    if (needed.size === 0) return;

    const loaded: Record<string, ResourceRow[]> = {};

    await Promise.all(
      Array.from(needed).map(async (key) => {
        try {
          loaded[key] = await listResource<ResourceRow>(key as ResourceKey, { limit: 500 });
        } catch {
          loaded[key] = [];
        }
      }),
    );

    setOptions(loaded);
  }, [config.fields]);

  useEffect(() => {
    void loadRows();
    void loadOptions();
  }, [loadRows, loadOptions]);

  const filteredRows = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return rows;

    return rows.filter((row) =>
      config.searchKeys.some((key) => String(row[key] ?? "").toLowerCase().includes(query)),
    );
  }, [rows, search, config.searchKeys]);

  const openCreate = () => {
    setEditingRow(null);
    setFormValues(initialFormValues(config.fields, null));
    setFormError(null);
    setModalOpen(true);
  };

  const openEdit = (row: ResourceRow) => {
    setEditingRow(row);
    setFormValues(initialFormValues(config.fields, row));
    setFormError(null);
    setModalOpen(true);
  };

  const closeModal = () => {
    if (saving) return;
    setModalOpen(false);
    setEditingRow(null);
    setFormError(null);
  };

  const buildPayload = (editing: boolean): Record<string, unknown> => {
    const payload: Record<string, unknown> = {};

    for (const field of config.fields) {
      if (!isFieldVisible(field, editing)) continue;

      const raw = formValues[field.name];

      if (field.type === "checkbox") {
        payload[field.name] = Boolean(raw);
        continue;
      }

      const text = String(raw ?? "").trim();
      const required = isFieldRequired(field, editing);

      if (text === "") {
        if (required) {
          throw new Error(`${field.label} is required.`);
        }

        if (field.type === "password" && editing) {
          continue; // Keep the current password when the field is empty.
        }

        payload[field.name] = null;
        continue;
      }

      if (field.type === "number" || field.type === "select") {
        const numeric = Number(text);
        const shouldBeNumber =
          field.type === "number" ||
          field.options?.some((option) => typeof option.value === "number");

        payload[field.name] = shouldBeNumber && Number.isFinite(numeric) ? numeric : text;
      } else {
        payload[field.name] = text;
      }
    }

    return payload;
  };

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setFormError(null);

    const editing = editingRow !== null;
    let payload: Record<string, unknown>;

    try {
      payload = buildPayload(editing);
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Check the form values.");
      return;
    }

    setSaving(true);

    try {
      if (editing && editingRow) {
        await updateResource(resource, Number(editingRow.id), payload);
      } else {
        await createResource(resource, payload);
      }
      setModalOpen(false);
      setEditingRow(null);
      await loadRows();
    } catch (error) {
      setFormError(error instanceof ApiError ? error.message : "Could not save the record.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    setDeleteError(null);

    try {
      await deleteResource(resource, Number(deleteTarget.id));
      setDeleteTarget(null);
      await loadRows();
    } catch (error) {
      setDeleteError(error instanceof ApiError ? error.message : "Could not delete the record.");
    } finally {
      setDeleting(false);
    }
  };

  const fieldOptions = (field: FieldDef) => {
    if (field.optionsResource) {
      const source = options[field.optionsResource] ?? [];
      const label = field.optionLabel ?? ((row: ResourceRow) => `#${row.id}`);
      return source.map((row) => ({
        value: optionValueKey(row.id),
        label: `${label(row)}`,
      }));
    }

    return (field.options ?? []).map((option) => ({
      value: optionValueKey(option.value),
      label: option.label,
    }));
  };

  return (
    <>
      <PageHeader
        title={config.title}
        subtitle={config.description}
        actions={
          canCreate ? (
            <button type="button" className="btn btn-primary" onClick={openCreate}>
              + New {config.singular}
            </button>
          ) : null
        }
      />

      <ErrorBanner message={loadError} />

      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">{config.title}</div>
            <div className="card-subtitle">
              {rows.length} {rows.length === 1 ? "record" : "records"}
              {search ? ` · ${filteredRows.length} match your search` : ""}
            </div>
          </div>
          <div className="toolbar">
            <input
              type="search"
              className="search-input"
              placeholder={`Search ${config.title.toLowerCase()}…`}
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              aria-label="Search records"
            />
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => void loadRows()}>
              Refresh
            </button>
          </div>
        </div>

        {loading ? (
          <Spinner label={`Loading ${config.title.toLowerCase()}…`} />
        ) : filteredRows.length === 0 ? (
          <EmptyState
            icon="🗂️"
            title={rows.length === 0 ? `No ${config.title.toLowerCase()} yet` : "No records match your search"}
            hint={canCreate && rows.length === 0 ? `Use "New ${config.singular}" to add the first record.` : undefined}
          />
        ) : (
          <div className="table-wrap">
            <table className="data">
              <thead>
                <tr>
                  {config.columns.map((column) => (
                    <th key={column.key}>{column.label}</th>
                  ))}
                  {canEdit || canDelete ? <th style={{ textAlign: "right" }}>Actions</th> : null}
                </tr>
              </thead>
              <tbody>
                {filteredRows.map((row) => (
                  <tr key={String(row.id)}>
                    {config.columns.map((column) => (
                      <td key={column.key}>{renderCell(column, row)}</td>
                    ))}
                    {canEdit || canDelete ? (
                      <td>
                        <div className="cell-actions">
                          {canEdit ? (
                            <button type="button" className="btn btn-secondary btn-sm" onClick={() => openEdit(row)}>
                              Edit
                            </button>
                          ) : null}
                          {canDelete ? (
                            <button
                              type="button"
                              className="btn btn-danger btn-sm"
                              onClick={() => {
                                setDeleteError(null);
                                setDeleteTarget(row);
                              }}
                            >
                              Delete
                            </button>
                          ) : null}
                        </div>
                      </td>
                    ) : null}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen ? (
        <Modal
          title={editingRow ? `Edit ${config.singular}` : `New ${config.singular}`}
          onClose={closeModal}
          footer={
            <>
              <button type="button" className="btn btn-secondary" onClick={closeModal} disabled={saving}>
                Cancel
              </button>
              <button type="submit" form="resource-form" className="btn btn-primary" disabled={saving}>
                {saving ? "Saving…" : editingRow ? "Save changes" : `Create ${config.singular}`}
              </button>
            </>
          }
        >
          <form id="resource-form" className="stack" onSubmit={handleSubmit} noValidate>
            {formError ? <div className="form-error">{formError}</div> : null}
            <div className="form-grid">
              {config.fields.filter((field) => isFieldVisible(field, editingRow !== null)).map((field) => {
                const value = formValues[field.name];
                const required = isFieldRequired(field, editingRow !== null);
                const id = `field-${field.name}`;
                const label = `${field.label}${required ? " *" : ""}`;

                if (field.type === "checkbox") {
                  return (
                    <div key={field.name} className={`field-check${field.full ? " full" : ""}`}>
                      <input
                        id={id}
                        type="checkbox"
                        checked={Boolean(value)}
                        onChange={(event) =>
                          setFormValues((current) => ({ ...current, [field.name]: event.target.checked }))
                        }
                      />
                      <label htmlFor={id} style={{ margin: 0 }}>
                        {field.label}
                      </label>
                    </div>
                  );
                }

                return (
                  <div key={field.name} className={`field${field.full || field.type === "textarea" ? " full" : ""}`}>
                    <label htmlFor={id}>{label}</label>

                    {field.type === "select" ? (
                      <select
                        id={id}
                        value={String(value ?? "")}
                        onChange={(event) =>
                          setFormValues((current) => ({ ...current, [field.name]: event.target.value }))
                        }
                        required={required}
                      >
                        <option value="">— Select {field.label.toLowerCase()} —</option>
                        {fieldOptions(field).map((option) => (
                          <option key={option.value} value={option.value}>
                            {option.label}
                          </option>
                        ))}
                      </select>
                    ) : field.type === "textarea" ? (
                      <textarea
                        id={id}
                        value={String(value ?? "")}
                        placeholder={field.placeholder}
                        onChange={(event) =>
                          setFormValues((current) => ({ ...current, [field.name]: event.target.value }))
                        }
                      />
                    ) : (
                      <input
                        id={id}
                        type={field.type ?? "text"}
                        value={String(value ?? "")}
                        placeholder={field.placeholder}
                        autoComplete={field.type === "password" ? "new-password" : "off"}
                        step={field.type === "number" ? "any" : undefined}
                        onChange={(event) =>
                          setFormValues((current) => ({ ...current, [field.name]: event.target.value }))
                        }
                        required={required}
                      />
                    )}

                    {field.help ? (
                      <span style={{ fontSize: 12, color: "var(--muted)" }}>{field.help}</span>
                    ) : null}
                  </div>
                );
              })}
            </div>
          </form>
        </Modal>
      ) : null}

      {deleteTarget ? (
        <Modal
          title={`Delete ${config.singular}`}
          size="sm"
          onClose={() => {
            if (!deleting) setDeleteTarget(null);
          }}
          footer={
            <>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setDeleteTarget(null)}
                disabled={deleting}
              >
                Cancel
              </button>
              <button type="button" className="btn btn-danger" onClick={() => void handleDelete()} disabled={deleting}>
                {deleting ? "Deleting…" : "Delete"}
              </button>
            </>
          }
        >
          <div className="stack">
            {deleteError ? <div className="form-error">{deleteError}</div> : null}
            <p>
              Delete <strong>#{String(deleteTarget.id)}</strong>? This cannot be undone. Records linked to it may
              block the delete.
            </p>
          </div>
        </Modal>
      ) : null}
    </>
  );
}
