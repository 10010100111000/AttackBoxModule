import React, { useEffect, useState } from "react";
import axios from "axios";

const API_BASE_URL = "http://api.heal.ttp";

export default function Profile({ token }) {
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    axios.get(API_BASE_URL + "/profile", {
      headers: { Authorization: "Bearer " + token }
    }).then(response => {
      if (active) setProfile(response.data);
    }).catch(failure => {
      if (active) setError(failure.response?.data?.errors || "Unable to load profile.");
    });
    return () => { active = false; };
  }, [token]);

  return (
    <section className="panel profile-panel">
      <h1>Profile</h1>
      {error && <p className="error" role="alert">{error}</p>}
      {!profile && !error && <p role="status">Loading profile...</p>}
      {profile && (
        <dl className="profile-details">
          <dt>Full name</dt><dd>{profile.fullname}</dd>
          <dt>Username</dt><dd>{profile.username}</dd>
          <dt>Email address</dt><dd>{profile.email}</dd>
          <dt>Admin</dt><dd>{profile.is_admin ? "Yes" : "No"}</dd>
        </dl>
      )}
    </section>
  );
}
