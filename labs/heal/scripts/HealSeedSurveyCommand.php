<?php

Yii::app()->loadHelper('admin/import');
require_once(APPPATH . 'helpers/replacements_helper.php');
require_once(APPPATH . 'helpers/expressions/em_manager_helper.php');
require_once(APPPATH . 'helpers/expressions/em_core_helper.php');
require_once(APPPATH . 'helpers/admin/activate_helper.php');

class HealSeedSurveyCommand extends CConsoleCommand
{
    private const SURVEY_ID = 552933;
    private const SOURCE_GROUP_ID = '5';
    private const SOURCE_QUESTION_ID = '40';
    private const QUESTION_TEXT = 'What features can we add more to make the webapp more usable by its users?';

    public function run($args)
    {
        Yii::import('application.helpers.common_helper', true);

        if (empty($args[0]) || !is_file($args[0])) {
            throw new RuntimeException('Usage: healseedsurvey <survey.lss>');
        }

        $temporarySurvey = $this->prepareOriginalSurvey($args[0]);
        try {
            $this->reserveOriginalSurveyIds();
            Yii::app()->session->add('loginID', 1);
            $result = importSurveyFile($temporarySurvey, false, 'Make PDF & PNG export better?', self::SURVEY_ID);
        } finally {
            if (is_file($temporarySurvey)) {
                unlink($temporarySurvey);
            }
        }

        if (!is_array($result) || empty($result['newsid'])) {
            throw new RuntimeException('LimeSurvey survey import failed: ' . json_encode($result));
        }

        $survey = Survey::model()->findByPk((int) $result['newsid']);
        if (empty($survey)) {
            throw new RuntimeException('Imported LimeSurvey survey could not be loaded.');
        }

        $questions = Yii::app()->db->createCommand(
            'SELECT q.qid, q.gid, q.type, ql.question
             FROM {{questions}} q
             INNER JOIN {{question_l10ns}} ql ON ql.qid = q.qid
             WHERE q.sid = :sid AND ql.language = :language'
        )->queryAll(true, array(
            ':sid' => self::SURVEY_ID,
            ':language' => 'en',
        ));
        if (
            count($questions) !== 1
            || (int) $questions[0]['gid'] !== 2
            || (int) $questions[0]['qid'] !== 2
            || $questions[0]['type'] !== 'X'
            || trim(strip_tags($questions[0]['question'])) !== self::QUESTION_TEXT
        ) {
            throw new RuntimeException('Imported Heal survey does not match the original single display-only question.');
        }

        $activation = (new SurveyActivator($survey))->activate();
        if (!isset($activation['status']) || $activation['status'] !== 'OK') {
            throw new RuntimeException('LimeSurvey survey activation failed: ' . json_encode($activation));
        }

        echo (string) $survey->sid;
    }

    private function prepareOriginalSurvey($sourcePath)
    {
        libxml_use_internal_errors(true);
        $xml = simplexml_load_file($sourcePath, 'SimpleXMLElement', LIBXML_NONET | LIBXML_PARSEHUGE);
        if ($xml === false) {
            throw new RuntimeException('Could not parse the pinned LimeSurvey survey export.');
        }

        $this->keepRows($xml->groups->rows, 'gid', array(self::SOURCE_GROUP_ID));
        $this->keepRows($xml->questions->rows, 'qid', array(self::SOURCE_QUESTION_ID));
        $this->keepRows($xml->question_attributes->rows, 'qid', array(self::SOURCE_QUESTION_ID));

        foreach (array('answers', 'subquestions', 'defaultvalues', 'conditions', 'assessments', 'quota', 'quotals', 'quotamembers', 'survey_url_parameters') as $table) {
            if (isset($xml->{$table}->rows)) {
                $this->clearRows($xml->{$table}->rows);
            }
        }

        if (!isset($xml->groups->rows->row[0]) || !isset($xml->questions->rows->row[0])) {
            throw new RuntimeException('The pinned LimeSurvey export no longer contains the expected display-only question.');
        }

        $group = $xml->groups->rows->row[0];
        $group->group_name = 'Feedback';
        $group->description = '';
        $group->group_order = '1';

        $question = $xml->questions->rows->row[0];
        $question->type = 'X';
        $question->title = 'feedback';
        $question->question = self::QUESTION_TEXT;
        $question->help = '';
        $question->question_order = '1';
        $question->mandatory = 'N';
        $question->relevance = '1';

        if (isset($xml->surveys->rows->row[0])) {
            $survey = $xml->surveys->rows->row[0];
            $survey->format = 'G';
            $survey->anonymized = 'Y';
            $survey->usecookie = 'N';
            $survey->allowregister = 'N';
            $survey->allowsave = 'N';
            $survey->usetokens = 'N';
            $survey->showwelcome = 'N';
            $survey->showprogress = 'N';
            $survey->questionindex = '0';
            $survey->additional_languages = '';
        }

        if (isset($xml->surveys_languagesettings->rows->row[0])) {
            $settings = $xml->surveys_languagesettings->rows->row[0];
            $settings->surveyls_title = 'Make PDF & PNG export better?';
            $settings->surveyls_description = 'This survey is anonymous. No identifying information is stored unless explicitly asked for.';
            $settings->surveyls_welcometext = '';
            $settings->surveyls_endtext = 'Your survey responses have been recorded.';
        }

        $temporaryBase = tempnam(sys_get_temp_dir(), 'heal-survey-');
        if ($temporaryBase === false) {
            throw new RuntimeException('Could not allocate a temporary path for the reduced Heal survey export.');
        }
        $temporaryPath = $temporaryBase . '.lss';
        if (!rename($temporaryBase, $temporaryPath)) {
            @unlink($temporaryBase);
            throw new RuntimeException('Could not assign the required .lss extension to the reduced Heal survey export.');
        }
        if (file_put_contents($temporaryPath, $xml->asXML()) === false) {
            @unlink($temporaryPath);
            throw new RuntimeException('Could not write the reduced original Heal survey export.');
        }

        return $temporaryPath;
    }

    private function reserveOriginalSurveyIds()
    {
        $db = Yii::app()->db;
        $groupCount = (int) $db->createCommand('SELECT COUNT(*) FROM lime_groups')->queryScalar();
        $questionCount = (int) $db->createCommand('SELECT COUNT(*) FROM lime_questions')->queryScalar();
        if ($groupCount !== 0 || $questionCount !== 0) {
            throw new RuntimeException('Heal survey seeding requires an empty LimeSurvey question catalog.');
        }

        $db->createCommand("SELECT setval(pg_get_serial_sequence('lime_groups', 'gid'), 1, true)")->queryScalar();
        $db->createCommand("SELECT setval(pg_get_serial_sequence('lime_questions', 'qid'), 1, true)")->queryScalar();
    }

    private function keepRows($rows, $field, $allowed)
    {
        if (!isset($rows->row)) {
            return;
        }
        for ($index = count($rows->row) - 1; $index >= 0; $index--) {
            $row = $rows->row[$index];
            if (!in_array((string) $row->{$field}, $allowed, true)) {
                unset($rows->row[$index]);
            }
        }
    }

    private function clearRows($rows)
    {
        if (!isset($rows->row)) {
            return;
        }
        for ($index = count($rows->row) - 1; $index >= 0; $index--) {
            unset($rows->row[$index]);
        }
    }
}
