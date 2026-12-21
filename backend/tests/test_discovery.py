from app.tools.applications.discovery import(
    discover_applications
)

applications = discover_applications()

print(f"discovered {len(applications)} applications:\n")

for application in applications:
    print(f"name: {application['name']}")
    print(f"sources: {application['sources']}")
    print(f"app id: {application['app_id']}")
    print(f"shortcut: {application['shortcut']}")
    print("-" * 60)