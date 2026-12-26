#!/usr/bin/env ruby
# Enforce per-Lab GitHub Actions trigger isolation.
require "yaml"

ROOT = File.expand_path("..", __dir__)
WORKFLOWS = File.join(ROOT, ".github", "workflows")

# These workflows are intentionally repository-wide. Each must retain its
# documented change-scoped behavior; adding a workflow here requires review.
GLOBAL_WORKFLOWS = {
  "lab-images.yml" => "repository-wide image planner; build matrix selects changed Lab Dockerfiles only",
  "web-curriculum.yml" => "repository-wide curriculum/catalog consistency; does not build or exploit targets",
  "workflow-lint.yml" => "repository-wide GitHub Actions syntax and reference checks",
  "domain-policy.yml" => "repository-wide static hostname and mapping policy; never builds target images",
  "challenge-layout.yml" => "repository-wide Challenge directory layout contract",
  "challenge-progressive-content.yml" => "multi-Lab Challenge contract; individual groups are gated by changed paths"
}.freeze

GLOBAL_PATH_PREFIXES = %w[catalog/ docs/].freeze
GLOBAL_SCRIPT_PATHS = %w[
  scripts/generate_lab_skill_coverage.py
  scripts/validate_web_curriculum.py
  scripts/validate_web_workflow_refs.py
  scripts/validate_lab_image_catalog.py
  scripts/migrate_legacy_lab_images.py
].freeze

def workflow_triggers(document)
  document["on"] || document[true] || {}
end

def normalize_patterns(value)
  Array(value).compact.map(&:to_s)
end

def branch_can_target_main?(event, config)
  branches = config["branches"]
  ignored = normalize_patterns(config["branches-ignore"])
  return false if ignored.any? { |pattern| pattern == "main" || pattern == "refs/heads/main" }

  return true if branches.nil? || branches.empty?

  normalize_patterns(branches).any? do |pattern|
    pattern == "main" || pattern == "refs/heads/main" || pattern == "**"
  end
end

def lab_scopes(patterns)
  patterns.filter_map do |pattern|
    next if pattern.start_with?("!")

    match = pattern.match(%r{\Alabs/([^/*?{}]+)(?:/|\z)})
    match && match[1]
  end.uniq.sort
end

def broad_lab_patterns(patterns)
  patterns.reject { |pattern| pattern.start_with?("!") }.select do |pattern|
    pattern == "labs/**" || pattern == "labs/*" ||
      pattern.match?(%r{\Alabs/\*\*/}) ||
      pattern.match?(%r{\Alabs/\*/})
  end
end

def broad_challenge_patterns(patterns)
  patterns.reject { |pattern| pattern.start_with?("!") }.select do |pattern|
    pattern == "challenges/**" || pattern == "challenges/*" ||
      pattern.match?(%r{\Achallenges/\*\*/})
  end
end

def global_path_patterns(patterns)
  patterns.reject { |pattern| pattern.start_with?("!") }.select do |pattern|
    GLOBAL_PATH_PREFIXES.any? { |prefix| pattern.start_with?(prefix) } ||
      GLOBAL_SCRIPT_PATHS.include?(pattern)
  end
end

errors = []
checked = 0
global_count = 0

Dir.glob(File.join(WORKFLOWS, "*.yml")).sort.each do |file|
  name = File.basename(file)
  begin
    document = YAML.load_file(file, aliases: true)
  rescue StandardError => error
    errors << "#{name}: YAML could not be parsed: #{error.message}"
    next
  end

  unless document.is_a?(Hash)
    errors << "#{name}: workflow document must be a YAML mapping"
    next
  end

  triggers = workflow_triggers(document)
  unless triggers.is_a?(Hash)
    errors << "#{name}: workflow triggers must be a mapping"
    next
  end

  global = GLOBAL_WORKFLOWS.key?(name)
  global_count += 1 if global
  if global
    case name
    when "lab-images.yml"
      planner = document.dig("jobs", "plan").to_s
      build_condition = document.dig("jobs", "build", "if").to_s
      source = File.read(file)
      unless planner.include?("selected_dirs") &&
             source.include?("newly_unpublished") &&
             source.include?("base_catalog_text")
        errors << "#{name}: global exemption requires a changed-Lab planner that does not fan out on unrelated catalog edits"
      end
      unless source.include?("rel.suffix.lower() == '.md'")
        errors << "#{name}: Markdown documentation inside a Lab directory must not trigger image builds"
      end
      unless build_condition.include?("always()") &&
             build_condition.include?("needs.plan.result") &&
             build_condition.include?("needs.plan.outputs.has_labs")
        errors << "#{name}: build must run when the plan succeeds even if optional migration jobs were skipped"
      end
    when "challenge-progressive-content.yml"
      unless File.read(file).include?("Detect changed Challenge groups") &&
             File.read(file).include?("steps.changed.outputs.")
        errors << "#{name}: global exemption requires per-group change detection"
      end
    when "web-curriculum.yml"
      if File.read(file).match?(/docker build|docker\/build-push-action/)
        errors << "#{name}: global curriculum validation must not build target images"
      end
    end
  end

  if triggers.key?("workflow_run") && !global
    errors << "#{name}: workflow_run can couple this Lab to another workflow's completion"
  end
  if triggers.key?("repository_dispatch") && !global
    errors << "#{name}: repository_dispatch bypasses per-Lab path isolation"
  end

  %w[push pull_request pull_request_target].each do |event|
    next unless triggers.key?(event)

    config = triggers[event]
    config = {} unless config.is_a?(Hash)
    patterns = normalize_patterns(config["paths"])

    if patterns.empty?
      unless global
        errors << "#{name} (#{event}): missing explicit paths filter; unrelated pushes/PRs can trigger it"
      end
      next
    end

    scopes = lab_scopes(patterns)
    broad_labs = broad_lab_patterns(patterns)
    broad_challenges = broad_challenge_patterns(patterns)

    unless global
      if scopes.length > 1
        errors << "#{name} (#{event}): watches multiple Lab directories: #{scopes.join(', ')}"
      end
      unless broad_labs.empty?
        errors << "#{name} (#{event}): broad Lab path filter #{broad_labs.join(', ')}"
      end
      unless broad_challenges.empty?
        errors << "#{name} (#{event}): broad Challenge path filter #{broad_challenges.join(', ')}"
      end

      shared = global_path_patterns(patterns)
      if !shared.empty? && branch_can_target_main?(event, config)
        errors << "#{name} (#{event}): main can trigger this Lab from shared files: #{shared.join(', ')}"
      end
    end

    checked += 1
  end
end

if errors.any?
  warn "CI ISOLATION VALIDATION FAILED:"
  errors.each { |error| warn "- #{error}" }
  exit 1
end

puts "PASS: #{checked} push/PR/PR-target trigger blocks checked across #{Dir.glob(File.join(WORKFLOWS, "*.yml")).length} workflows."
puts "PASS: #{global_count} explicitly reviewed repository-wide workflows retain scoped responsibilities."
