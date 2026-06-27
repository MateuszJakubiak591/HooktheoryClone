const API_ROOT = "/api";

async function request(path, options = {}) {
  const response = await fetch(`${API_ROOT}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    },
    ...options
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json();
  if (!response.ok) {
    throw new Error(JSON.stringify(data.errors || data));
  }
  return data;
}

export function fetchProgressions() {
  return request("/progressions/");
}

export function createProgression(payload) {
  return request("/progressions/", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function updateProgression(id, payload) {
  return request(`/progressions/${id}/`, {
    method: "PATCH",
    body: JSON.stringify(payload)
  });
}

export function deleteProgression(id) {
  return request(`/progressions/${id}/`, {
    method: "DELETE"
  });
}

export function fetchTheory(mode) {
  return request(`/theory/suggestions/?mode=${mode}`);
}
