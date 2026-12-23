import React from "react";

const SURVEY_URL = "http://take-survey.heal.ttp/index.php/552933?lang=en";

export default function TakeSurvey() {
  return (
    <section className="panel survey-panel">
      <h1>Survey</h1>
      <p>Share your feedback about the Fast Resume Builder.</p>
      <a className="action-link" href={SURVEY_URL} target="_blank" rel="noreferrer">
        Take the Survey
      </a>
    </section>
  );
}
