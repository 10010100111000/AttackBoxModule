import React, { useEffect, useState } from "react";

const SURVEY_HOST = "http://take-survey.heal.ttp";

export default function TakeSurvey() {
  const [surveyId, setSurveyId] = useState(null);
  const [unavailable, setUnavailable] = useState(false);

  useEffect(() => {
    let active = true;

    fetch("/survey.json", { cache: "no-store" })
      .then(response => {
        if (!response.ok) throw new Error("Survey configuration is unavailable");
        return response.json();
      })
      .then(data => {
        const id = Number(data.surveyId);
        if (!Number.isSafeInteger(id) || id < 1) {
          throw new Error("Survey configuration contains an invalid ID");
        }
        if (active) setSurveyId(id);
      })
      .catch(() => {
        if (active) setUnavailable(true);
      });

    return () => {
      active = false;
    };
  }, []);

  if (!surveyId) {
    return (
      <span className="survey-link" aria-live="polite">
        {unavailable ? "Survey unavailable" : "Loading survey..."}
      </span>
    );
  }

  return (
    <a className="survey-link" href={SURVEY_HOST + "/index.php/" + surveyId + "?lang=en"} target="_blank" rel="noreferrer">
      Survey
    </a>
  );
}
