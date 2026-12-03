<?php

namespace App\Http\Controllers;

class HealthChecker
{
    public static function check($webhookUrl, $monitoredUrl, $onlyError = false): array
    {
        $json = ['webhookUrl' => $webhookUrl, 'monitoredUrl' => $monitoredUrl];

        // Mirrors the original behavior: PHP follows HTTP redirects and accepts local stream-wrapper paths.
        $res = @file_get_contents($monitoredUrl, false);

        if ($res !== false) {
            // A successful check is healthy even when onlyError suppresses delivery.
            // The caller still needs the status to render accurate Test feedback.
            $json['health'] = 'up';
            if ($onlyError) {
                return $json;
            }

            $json['body'] = $res;
            if (isset($http_response_header)) {
                $headers = [];
                $json['message'] = $http_response_header[0];
                for ($i = 0; $i < count($http_response_header); $i++) {
                    $split = explode(':', $http_response_header[$i], 2);
                    if (count($split) === 2) {
                        $headers[trim($split[0])] = trim($split[1]);
                    }
                }
                $json['headers'] = $headers;
            }
        } else {
            $json['health'] = 'down';
        }

        $content = json_encode($json);
        $curl = curl_init($webhookUrl);
        curl_setopt($curl, CURLOPT_HEADER, false);
        curl_setopt($curl, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($curl, CURLOPT_HTTPHEADER, ['Content-type: application/json']);
        curl_setopt($curl, CURLOPT_POST, true);
        curl_setopt($curl, CURLOPT_POSTFIELDS, $content);
        curl_exec($curl);
        curl_close($curl);

        return $json;
    }
}
