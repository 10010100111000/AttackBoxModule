<?php
$endpoint = 'http://127.0.0.1:8080/index.php/admin/remotecontrol';
$surveyFile = '/opt/heal/sample-survey.lss';

function rpcCall($endpoint, $method, $params)
{
    static $requestId = 0;
    $requestId++;
    $payload = json_encode(array('method' => $method, 'params' => $params, 'id' => $requestId));
    $curl = curl_init($endpoint);
    curl_setopt_array($curl, array(
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => $payload,
        CURLOPT_HTTPHEADER => array('Content-Type: application/json'),
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 10,
        CURLOPT_TIMEOUT => 90,
    ));
    $response = curl_exec($curl);
    if ($response === false) {
        $error = curl_error($curl);
        curl_close($curl);
        throw new RuntimeException('RemoteControl request failed: ' . $error);
    }
    $status = curl_getinfo($curl, CURLINFO_HTTP_CODE);
    curl_close($curl);
    $decoded = json_decode($response, true);
    if ($status < 200 || $status >= 300 || !is_array($decoded) || isset($decoded['error'])) {
        throw new RuntimeException('RemoteControl returned an invalid response: ' . $response);
    }
    return isset($decoded['result']) ? $decoded['result'] : null;
}

if (!is_file($surveyFile)) {
    throw new RuntimeException('Pinned LimeSurvey demo survey is missing.');
}
$sessionKey = rpcCall($endpoint, 'get_session_key', array('ralph', '147258369'));
if (!is_string($sessionKey) || $sessionKey === '') {
    throw new RuntimeException('Could not obtain the LimeSurvey RemoteControl session.');
}
try {
    $surveyData = base64_encode(file_get_contents($surveyFile));
    $surveyId = rpcCall($endpoint, 'import_survey', array($sessionKey, $surveyData, 'lss', 'Heal Feedback Survey'));
    if (!is_numeric($surveyId) || (int) $surveyId < 1) {
        throw new RuntimeException('LimeSurvey did not return a usable survey ID: ' . json_encode($surveyId));
    }
    rpcCall($endpoint, 'activate_survey', array($sessionKey, (int) $surveyId));
    file_put_contents('/var/lib/ttp/heal/survey-id', (string) ((int) $surveyId));
    file_put_contents('/home/ralph/resume-builder-frontend/public/survey.json', json_encode(array('surveyId' => (int) $surveyId)));
} finally {
    rpcCall($endpoint, 'release_session_key', array($sessionKey));
}
