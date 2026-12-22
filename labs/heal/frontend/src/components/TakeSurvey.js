import React, { useEffect, useState } from "react";

const SURVEY_HOST = "http://take-survey.heal.ttp";

export default function TakeSurvey() {
  const [surveyId, setSurveyId] = useState(552933);

  useEffect(() => {
    fetch("/survey.json")
      .then(response => response.json())
      .then(data => setSurveyId(data.surveyId || 552933))
      .catch(() => setSurveyId(552933));
  }, []);

  return (
    <a className="survey-link" href={SURVEY_HOST + "/index.php/" + surveyId + "?lang=en"} target="_blank" rel="noreferrer">
      Survey
    </a>
  );
}
