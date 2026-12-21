from app.tools.applications.controller import(
    launch_application,
    get_registered_applications
)

print(get_registered_applications())
print(launch_application("notepad"))