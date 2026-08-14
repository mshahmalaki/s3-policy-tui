# S3 Policy Generator (TUI) 🚀

![S3 Policy Generator header](img/header.png)

A powerful Graphical Terminal User Interface (TUI) designed using the **Textual** library to simplify the creation of complex AWS S3 policies. Instead of manually typing JSON, this tool provides an interactive interface for defining conditions, resources, and actions.

![S3 Policy Generator](img/s3-policy-generator.png)

## ✨ Key Features

* **Interactive TUI:** A smooth user experience in the terminal environment powered by the advanced Textual library.
* **Statement Management:** Ability to add multiple Statements with unique identifiers (SIDs).
* **Smart Defaults:** Shortcut buttons for common resource types (Bucket, Object, and Prefix) to minimize typing errors.
* **Live Preview:** Real-time display of the generated JSON structure next to the editor panel.
* **Condition Management:** A dedicated section for defining complex conditional rules.
* **Direct Saving:** Option to automatically save the final output to a `policy.json` file.

## 🖼 Interface Preview

### Main Window

![Main window](img/main-window.png)

### Action Selector

![Actions selector](img/actions-selector.png)

### Statement Editor

![Statement editor](img/statement-editor.png)

## 🛠 Requirements

* Python version 3.8 or higher
* A terminal with support for colors and special characters (e.g., iTerm2, Windows Terminal, or Termux).

## 🚀 Installation & Setup

1. First, clone the repository or download the files:

```bash
git clone <repository-url>
cd s3_policy_generator
```

2. Install the application and its required dependencies:

```bash
python3 -m pip install -r requirements.txt
```

3. Run the application:

```bash
python3 s3_policy_tui.py
# or, after installation:
s3-policy-tui
```

## ⌨️ Shortcuts

While running the application, you can use the following keys for quick navigation and actions:

| Key | Action | Description |
| :--- | :--- | :--- |
| `a` | **Add** | Add a new Statement to the list. |
| `e` | **Edit** | Edit the selected item in the list. |
| `d` | **Delete** | Delete the selected item (with confirmation). |
| `r` | **Refresh** | Instantly update the JSON output section. |
| `s` | **Save** | Save the final file to a local path. |
| `q` | **Quit** | Exit the application. |

## 🏗 Application Architecture

The project follows a `src/` package layout. Domain models and policy
serialization have no dependency on Textual, which keeps them easy to test and
reuse. The terminal UI is split into screens and reusable widgets, while file
writing is isolated in a service.

```text
src/s3_policy_generator/
├── models/       # IAM condition/statement models and policy assembly
├── services/     # Side effects such as saving JSON
├── screens/      # Modal editing flows
├── widgets/      # Reusable Textual controls
├── styles/       # TCSS styles, separate from Python
└── app.py        # UI composition and orchestration
```

Run the non-UI regression tests with:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## 📄 Sample Output (policy.json)

After using the **Save** feature, a file with the following structure will be generated:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3Read",
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": ["arn:aws:s3:::my-bucket/*"]
    }
  ]
}
```

---
*Made with ❤️ for easier AWS management.*
