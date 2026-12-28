"use client";

import { useEffect, useState } from "react";

import { fetchMyCourses } from "@/services/dashboard";
import { ApiError } from "@/utils/api";
import { Badge, EmptyState, ErrorBanner, Spinner } from "@/components/ui";
import type { MyCourse, Role } from "@/types/api";

export default function MyCoursesCard({ role }: { role: Role }) {
  const [courses, setCourses] = useState<MyCourse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    fetchMyCourses(controller.signal)
      .then(setCourses)
      .catch((caught) => {
        if (controller.signal.aborted) return;
        setError(caught instanceof ApiError ? caught.message : "Could not load courses.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
  }, []);

  return (
    <div className="card">
      <div className="card-header">
        <div>
          <div className="card-title">{role === "Teacher" ? "My courses" : "My enrolled courses"}</div>
          <div className="card-subtitle">
            {role === "Teacher" ? "Course offerings assigned to you" : "Active enrolments for the current term"}
          </div>
        </div>
        {!loading && !error ? <Badge tone="indigo">{courses.length}</Badge> : null}
      </div>

      {error ? (
        <div className="card-body">
          <ErrorBanner message={error} />
        </div>
      ) : loading ? (
        <Spinner label="Loading courses…" />
      ) : courses.length === 0 ? (
        <EmptyState
          icon="📚"
          title="No courses yet"
          hint={
            role === "Teacher"
              ? "Courses appear here after an admin assigns you to a course offering."
              : "Courses appear here after an admin enrols you in a course offering."
          }
        />
      ) : (
        <div className="card-body">
          <div className="course-list">
            {courses.map((course) => (
              <div key={course.offering_id} className="course-item">
                <div style={{ minWidth: 0 }}>
                  <div className="course-code">{course.course_code ?? `Offering #${course.offering_id}`}</div>
                  <div className="course-title">{course.course_title ?? "Untitled course"}</div>
                  <div className="course-meta">
                    {[
                      course.term_name,
                      course.cohort_code ? `Cohort ${course.cohort_code}` : null,
                      course.credit_hours !== null ? `${course.credit_hours} credits` : null,
                      course.session_count ? `${course.session_count} classes/week` : null,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </div>
                  {course.teachers.length > 0 ? (
                    <div className="course-meta">Teacher: {course.teachers.join(", ")}</div>
                  ) : null}
                </div>
                <div>
                  {course.status ? (
                    <Badge tone="cyan">{course.status}</Badge>
                  ) : course.course_type ? (
                    <Badge>{course.course_type}</Badge>
                  ) : null}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
