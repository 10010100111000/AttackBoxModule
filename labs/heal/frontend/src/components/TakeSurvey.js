import React from "react";

const SURVEY_URL = "http://take-survey.heal.ttp/index.php/552933?lang=en";

export default function TakeSurvey() {
  return (
    <a className="survey-link" href={SURVEY_URL} target="_blank" rel="noreferrer">
      Survey
    </a>
  );
}
