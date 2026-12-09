require "securerandom"

helper = Object.new.extend(CamaleonCms::HooksHelper)
site = CamaleonCms::Site.first

unless site
  site = CamaleonCms::Site.create!(
    name: "Facts",
    slug: "facts",
    taxonomy: "site"
  )
end

helper.current_site(site)
helper.site_after_install(site, "camaleon_first")

site.set_option("permit_create_account", true)
site.set_option("security_captcha_user_register", false)
site.set_option("need_validate_email", false)
site.set_option("filesystem_type", "s3")
site.set_option("filesystem_s3_access_key", ENV.fetch("FACTS_S3_ACCESS_KEY"))
site.set_option("filesystem_s3_secret_key", ENV.fetch("FACTS_S3_SECRET_KEY"))
site.set_option("filesystem_s3_bucket_name", "randomfacts")
site.set_option("filesystem_region", "us-east-1")
site.set_option("filesystem_s3_endpoint", "http://127.0.0.1:54321")
site.set_option("filesystem_s3_cloudfront", "")

# Replace upstream demo theme content with Facts editorial copy. These are
# real Camaleon theme custom fields, not a mocked frontend.
theme = site.get_theme("camaleon_first")
theme.set_field_value(
  "footer_left",
  "<h4>About Facts</h4><p>Facts is a public research notebook for curious minds.<br>Independent notes, clear sources and careful verification.</p>"
)
theme.set_field_value(
  "footer_center",
  "<h4>Explore</h4><p><a href=\"/\">Home</a><br><a href=\"/admin/login\">Contributor login</a><br><a href=\"/admin/register\">Create an account</a></p>"
)
theme.set_field_value(
  "footer_right",
  "<h4>Editorial Desk</h4><p>Research notes are maintained by the Facts editorial team.</p>"
)

sample_post = site.posts.where(slug: "sample-post").first
if sample_post
  sample_post.update!(
    title: "How We Verify a Claim",
    content: <<~HTML
      <p>Good research begins with a clear question and a reliable source.</p>
      <p>The Facts editorial team records the origin of each claim, checks it against independent material and keeps a note of what remains uncertain.</p>
    HTML
  )
  sample_post.set_thumb("/randomfacts/claim-verification.svg")
end

admin = site.users.admin_scope.first
if admin
  password = SecureRandom.hex(32)
  admin.update!(password: password, password_confirmation: password)
end

welcome = site.posts.where(slug: "welcome").first
if welcome
  welcome.update!(
    title: "Curiosity, one fact at a time",
    content: <<~HTML
      <p>Facts is a public research notebook for curious minds.</p>
      <p>Browse field notes, archive entries and short explainers from the Facts team.</p>
      <p><img src="/randomfacts/logo.svg" alt="Facts" width="96" height="96"></p>
    HTML
  )
  welcome.set_thumb("/randomfacts/research-notes.svg")
end

puts "Facts CMS bootstrap complete"
