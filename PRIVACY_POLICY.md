# Privacy Policy for TypoFlip

**Effective Date:** August 14, 2026

## Overview
TypoFlip ("the Application") is a source-available layout converter, password generator, and text utility designed with a **privacy-first** philosophy. This Privacy Policy outlines our data practices for the Application.

---

## Data Collection and Processing

### 1. Zero Personal Data Collection
TypoFlip does **not** collect, store, transmit, or share any personal information, user identifiers, device metadata, or usage analytics.

### 2. On-Device Local Processing
All functions—including keyboard layout conversion, password generation, clipboard operations, and live text transforms—are executed **100% locally on your device**. None of your inputs, generated passwords, or converted text leave your local hardware environment. Only the Privacy mode preference flag (`true`/`false`) is stored locally in the app's private data directory (`settings.json`); typed or converted text is never persisted.

### 3. Zero Network Communication
The Application does not require internet access, host any remote backend servers, or integrate third-party advertising, tracking, or telemetry SDKs.

### 4. Clipboard Operations & Privacy Mode
When you use the copy-to-clipboard feature, text is passed only to your operating system's native clipboard manager for direct use by you. On Android 13+, copied text is flagged as sensitive so it is hidden from system clipboard previews, and the clipboard is automatically cleared after 60 seconds if its contents remain unchanged. When Privacy mode is enabled, both text boxes are masked, reveal state resets when the app is paused or stopped, and Android `FLAG_SECURE` is set to block screenshots and app-switcher previews.

---

## Third-Party Services
The Application does not use any third-party analytics services, advertising networks, or external tracking tools.

---

## Children's Privacy
Because TypoFlip does not collect any personal data whatsoever, the Application is compatible with global privacy expectations, including the Children’s Online Privacy Protection Act (COPPA) and the General Data Protection Regulation (GDPR).

---

## Source-Available Verification
TypoFlip is transparent and source-available. Users and security researchers can review the complete source code at any time:
[https://github.com/DiegoUA/TypoFlip](https://github.com/DiegoUA/TypoFlip)

---

## Changes to This Privacy Policy
We may update this Privacy Policy from time to time. Any changes will be posted directly to this document with an updated effective date.

---

## Contact
If you have any questions or suggestions regarding this Privacy Policy, feel free to open an issue on the GitHub repository:
[https://github.com/DiegoUA/TypoFlip/issues](https://github.com/DiegoUA/TypoFlip/issues)