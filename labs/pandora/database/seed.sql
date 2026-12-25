SET @now = UNIX_TIMESTAMP();
-- The target is preconfigured; mark both upstream first-run wizards as completed and disable online Update Manager checks for this offline lab.
INSERT INTO tconfig (token, value) VALUES
('auditdir', '/var/www/pandora/pandora_console'),
('initial_wizard', '1'),
('welcome_state', '-1'),
('autoupdate', '0'),
('pandora_uid', 'OFFLINE')
ON DUPLICATE KEY UPDATE value=VALUES(value);

-- The admin explicitly opted out of the Update Manager newsletter in the original wizard.
UPDATE tusuario SET middlename=-1 WHERE id_user='admin';

INSERT IGNORE INTO tconfig_os (id_os, name, description, icon_name) VALUES (1, 'Linux', 'Linux operating system', 'linux.png'), (2, 'Windows', 'Windows operating system', 'windows.png');

INSERT INTO tagente (nombre, direccion, comentarios, id_grupo, ultimo_contacto, modo, intervalo, id_os, os_version, agent_version, ultimo_contacto_remoto, disabled, remote, alias, alias_as_name, normal_count, warning_count, critical_count, total_count)
VALUES ('pandora-core', '127.0.0.1', 'Pandora FMS local monitoring node', 2, NOW(), 0, 300, 1, 'Debian GNU/Linux 10', '7.0NG.742', NOW(), 0, 0, 'pandora-core', 1, 3, 0, 0, 3);
SET @agent_core = LAST_INSERT_ID();

INSERT INTO tagente (nombre, direccion, comentarios, id_grupo, ultimo_contacto, modo, intervalo, id_os, os_version, agent_version, ultimo_contacto_remoto, disabled, remote, alias, alias_as_name, normal_count, warning_count, critical_count, total_count)
VALUES ('edge-router-01', '10.10.10.1', 'Branch network gateway', 4, DATE_SUB(NOW(), INTERVAL 4 MINUTE), 0, 300, 1, 'RouterOS 7.12', '7.0NG.742', DATE_SUB(NOW(), INTERVAL 4 MINUTE), 0, 1, 'edge-router-01', 1, 2, 1, 0, 3);
SET @agent_edge = LAST_INSERT_ID();

INSERT INTO tagente (nombre, direccion, comentarios, id_grupo, ultimo_contacto, modo, intervalo, id_os, os_version, agent_version, ultimo_contacto_remoto, disabled, remote, alias, alias_as_name, normal_count, warning_count, critical_count, total_count)
VALUES ('db-prod-01', '10.10.10.20', 'Primary application database', 8, DATE_SUB(NOW(), INTERVAL 2 MINUTE), 0, 300, 1, 'Debian GNU/Linux 10', '7.0NG.742', DATE_SUB(NOW(), INTERVAL 2 MINUTE), 0, 0, 'db-prod-01', 1, 2, 0, 0, 2);
SET @agent_db = LAST_INSERT_ID();

INSERT INTO tagente_modulo (id_agente, id_tipo_modulo, descripcion, extended_info, nombre, unit, module_interval, id_module_group, flag, id_modulo, disabled, history_data, critical_instructions, warning_instructions, unknown_instructions, disabled_types_event, module_macros, parent_module_id)
-- id_modulo references tmodule.id_module: 1=Agent module, 2=Network module.
VALUES
(@agent_core, 1, 'CPU utilization on the Pandora node', '', 'CPU Usage', '%', 300, 0, 1, 1, 0, 1, '', '', '', '', '', 0),
(@agent_core, 1, 'Available memory on the Pandora node', '', 'Available Memory', 'MB', 300, 0, 1, 1, 0, 1, '', '', '', '', '', 0),
(@agent_core, 2, 'Apache service availability', '', 'Apache Service', '', 300, 0, 1, 1, 0, 1, '', '', '', '', '', 0),
(@agent_edge, 7, 'Gateway ICMP response time', '', 'ICMP Latency', 'ms', 300, 0, 1, 2, 0, 1, '', '', '', '', '', 0),
(@agent_edge, 2, 'WAN interface operational state', '', 'WAN Interface', '', 300, 0, 1, 1, 0, 1, '', '', '', '', '', 0),
(@agent_db, 1, 'Active database connections', '', 'MySQL Connections', 'connections', 300, 0, 1, 1, 0, 1, '', '', '', '', '', 0),
(@agent_db, 2, 'Database service availability', '', 'MySQL Service', '', 300, 0, 1, 1, 0, 1, '', '', '', '', '', 0);

SET @m_cpu = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_core AND nombre='CPU Usage' LIMIT 1);
SET @m_mem = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_core AND nombre='Available Memory' LIMIT 1);
SET @m_apache = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_core AND nombre='Apache Service' LIMIT 1);
SET @m_ping = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_edge AND nombre='ICMP Latency' LIMIT 1);
SET @m_wan = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_edge AND nombre='WAN Interface' LIMIT 1);
SET @m_dbconn = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_db AND nombre='MySQL Connections' LIMIT 1);
SET @m_db = (SELECT id_agente_modulo FROM tagente_modulo WHERE id_agente=@agent_db AND nombre='MySQL Service' LIMIT 1);

INSERT INTO tagente_estado (id_agente_modulo, datos, timestamp, estado, known_status, id_agente, utimestamp, current_interval)
VALUES
(@m_cpu, 18.4, NOW(), 0, 1, @agent_core, @now, 300),
(@m_mem, 6144, NOW(), 0, 1, @agent_core, @now, 300),
(@m_apache, 1, NOW(), 0, 1, @agent_core, @now, 300),
(@m_ping, 1.8, NOW(), 0, 1, @agent_edge, @now, 300),
(@m_wan, 1, NOW(), 2, 1, @agent_edge, @now, 300),
(@m_dbconn, 42, NOW(), 0, 1, @agent_db, @now, 300),
(@m_db, 1, NOW(), 0, 1, @agent_db, @now, 300);

INSERT INTO tagente_datos (id_agente_modulo, datos, utimestamp) VALUES
(@m_cpu, 21.2, @now-3600), (@m_cpu, 19.8, @now-3000), (@m_cpu, 24.1, @now-2400), (@m_cpu, 16.7, @now-1800), (@m_cpu, 18.4, @now-900), (@m_cpu, 18.4, @now),
(@m_mem, 6021, @now-3600), (@m_mem, 5988, @now-3000), (@m_mem, 6094, @now-2400), (@m_mem, 6110, @now-1800), (@m_mem, 6144, @now-900), (@m_mem, 6144, @now),
(@m_ping, 1.7, @now-3600), (@m_ping, 1.9, @now-3000), (@m_ping, 1.8, @now-2400), (@m_ping, 2.1, @now-1800), (@m_ping, 1.8, @now-900), (@m_ping, 1.8, @now),
(@m_dbconn, 36, @now-3600), (@m_dbconn, 39, @now-3000), (@m_dbconn, 41, @now-2400), (@m_dbconn, 38, @now-1800), (@m_dbconn, 42, @now-900), (@m_dbconn, 42, @now);

INSERT INTO tevento (id_agente, id_usuario, id_grupo, estado, timestamp, evento, utimestamp, event_type, id_agentmodule, id_alert_am, criticity, user_comment, tags, source, id_extra, critical_instructions, warning_instructions, unknown_instructions, owner_user, ack_utimestamp, custom_data, module_status)
VALUES
(@agent_edge, 'admin', 4, 0, DATE_SUB(NOW(), INTERVAL 25 MINUTE), 'WAN interface entered warning state on edge-router-01', @now-1500, 'going_up_warning', @m_wan, 0, 3, '', 'network,wan', 'snmp', '', '', '', '', '', 0, '', 2),
(@agent_core, 'admin', 2, 0, DATE_SUB(NOW(), INTERVAL 2 HOUR), 'Pandora node restarted and monitoring services recovered', @now-7200, 'system', 0, 0, 1, '', 'system,availability', 'pandora', '', '', '', '', '', 0, '', 0),
(@agent_db, 'admin', 0, 0, DATE_SUB(NOW(), INTERVAL 1 DAY), 'Database connection count returned to normal', @now-86400, 'alert_recovered', @m_dbconn, 0, 2, '', 'database,connections', 'pandora', '', '', '', '', '', 0, '', 0),
(@agent_db, 'admin', (SELECT id_grupo FROM tagente WHERE id_agente=@agent_db), 0, DATE_SUB(NOW(), INTERVAL 4 HOUR), 'Maintenance validation reference: TTP{pandora_console_event_6d3a91b8e4c2750f}', @now-14400, 'system', 0, 0, 1, '', 'maintenance,review', 'pandora', '', '', '', '', '', 0, '', 0);

INSERT INTO treport (id_user, name, description, private, id_group, orientation)
VALUES ('admin', 'Daily Infrastructure Summary', 'Availability, capacity and event summary for monitored infrastructure.', 0, 0, 'vertical');
SET @report_id = LAST_INSERT_ID();
INSERT INTO treport_content (id_report, id_agent_module, type, period, `order`, name, description, id_agent, style)
VALUES (@report_id, @m_cpu, 'simple_graph', 86400, 1, 'Pandora CPU Usage', 'CPU utilization for the local Pandora node.', @agent_core, ''),
       (@report_id, @m_ping, 'simple_graph', 86400, 2, 'Gateway Latency', 'ICMP response time for the branch gateway.', @agent_edge, '');
