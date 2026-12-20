# Features & User Stories

LectureMemory — project documentation.

## 01 / Account & navigation
Accounts, access levels and workspace discovery

### US-01 — Create an account
**As a Guest,** I want to register so I can maintain my own learning workspace.
**Acceptance criteria:** Valid unique username/email, first and last name, matching valid passwords; new user can sign in.
**Wireframe:** WF-03

### US-02 — Sign in and out
**As a Registered user,** I want secure sign-in and sign-out so my workspace is protected.
**Acceptance criteria:** Valid credentials open workspace; invalid credentials show an error; logout ends session.
**Wireframe:** WF-02

### US-03 — Manage profile
**As a Registered user,** I want to update my identity and photo so my account stays current.
**Acceptance criteria:** Edit name, username and email; avatar can be uploaded or removed; role badge reflects permissions.
**Wireframe:** WF-04

### US-04 — Manage password
**As a Registered user,** I want to change or reset my password so I can regain or maintain access.
**Acceptance criteria:** Change requires current password; reset uses email token and a matching new password.
**Wireframe:** WF-05, 06

### US-05 — Search and customize
**As a Registered user,** I want to search lectures and switch themes so I can navigate efficiently.
**Acceptance criteria:** Search matches title, description or subject; only visible lectures appear; light/dark preference persists.
**Wireframe:** WF-01, 07

### US-06 — Manage user roles
**As an Admin,** I want to assign roles so users have the correct privileges.
**Acceptance criteria:** Admin-only management lists users and exposes role controls; unauthorized requests are denied.
**Wireframe:** WF-08

## 02 / Subjects & lectures
Organize courses, upload resources and manage original files

### US-07 — Organize subjects
**As a Registered user,** I want to create, update and delete subjects so I can group my course materials.
**Acceptance criteria:** Subject has name and optional description; list is scoped to user; deletion requires confirmation.
**Wireframe:** WF-09, 10

### US-08 — Upload lecture
**As a Registered user,** I want to attach lecture materials so they can be reviewed or enhanced.
**Acceptance criteria:** Select an owned subject, enter title and optional description, attach PDF and/or supported video; at least one file required.
**Wireframe:** WF-12

### US-09 — Manage lectures
**As an Owner / Admin,** I want to view, edit or delete lectures so the library stays accurate.
**Acceptance criteria:** List and detail show metadata; edits and deletion obey access and processing/publication state; deletion requires confirmation.
**Wireframe:** WF-11, 13, 14

### US-10 — Open original files
**As an Authorized viewer,** I want to open a lecture PDF or video so I can review the source material.
**Acceptance criteria:** Protected file endpoint checks access; available files open with a suitable content type; missing file is reported.
**Wireframe:** WF-13

### US-11 — Browse public library
**As a Registered user,** I want to discover published lectures so I can learn from shared materials.
**Acceptance criteria:** Public library lists published lectures; authorized detail and file links work without access to private content.
**Wireframe:** WF-15

## 03 / Publication workflow
Share materials with review controls and clear status

### US-12 — Request publication
**As a Student,** I want to submit an owned lecture so it can be shared when approved.
**Acceptance criteria:** Eligible private/rejected lecture becomes pending; student can see own requests and rejection reason, and withdraw.
**Wireframe:** WF-13, 16

### US-13 — Review publication
**As a Teacher / Admin,** I want to approve or reject pending lectures so only reviewed material is shared.
**Acceptance criteria:** Review queue contains pending items; approval publishes; rejection requires a reason; review state is saved.
**Wireframe:** WF-17, 13

### US-14 — Publish directly
**As a Teacher / Admin,** I want to publish eligible lectures so I can share teaching resources promptly.
**Acceptance criteria:** Permitted owner/admin action publishes directly with available source; unauthorized users cannot bypass review.
**Wireframe:** WF-13

### US-15 — Withdraw publication
**As an Owner / Admin,** I want to make a lecture private or cancel its request so I control its availability.
**Acceptance criteria:** Pending or published lecture moves back to private; public access is removed.
**Wireframe:** WF-13

## 04 / AI enhancement
Turn original learning materials into study-ready content

### US-16 — Start AI processing
**As a Lecture owner,** I want AI to analyze uploaded materials so I receive an enhanced lecture.
**Acceptance criteria:** Available PDF/video is required; a processing job is created or started; original lecture is preserved.
**Wireframe:** WF-13, 18

### US-17 — Monitor processing
**As a Lecture owner,** I want progress and job status so I know when my output is ready.
**Acceptance criteria:** Job list/detail reflect extraction, transcription (when video exists), analysis, PDF generation and completion or failure.
**Wireframe:** WF-18, 19

### US-18 — Review and download output
**As a Lecture owner,** I want the enhanced PDF and AI analysis so I can study from enriched material.
**Acceptance criteria:** Completed job exposes protected download; detail shows available extracted text, transcript, analysis and enhanced PDF.
**Wireframe:** WF-19

### US-19 — Recover or remove jobs
**As a Lecture owner,** I want to retry a failed job or remove it so I can manage processing history.
**Acceptance criteria:** Retry is available for eligible state; deletion of an eligible job preserves original lecture files.
**Wireframe:** WF-18

## 05 / AI study tools
Active recall through quizzes and terminology matching

### US-20 — Generate a quiz
**As a Registered user,** I want a quiz from my lecture PDF so I can practice its concepts.
**Acceptance criteria:** Select owned lecture with readable PDF and 10, 15 or 20 questions; generation creates four options with one correct answer each.
**Wireframe:** WF-20, 21

### US-21 — Take quiz and review results
**As a Quiz owner,** I want to answer questions and see feedback so I can identify gaps.
**Acceptance criteria:** Choose one answer per question; submit valid answers; score and explanations are displayed and persisted.
**Wireframe:** WF-22, 23

### US-22 — Create Term Match
**As a Registered user,** I want AI to extract terminology from my chosen lecture PDF so I can practice definitions.
**Acceptance criteria:** Choose subject, eligible lecture and term count; generate distinct terms/definitions; terms remain in source language and explanations in Arabic.
**Wireframe:** WF-24, 25

### US-23 — Match and receive feedback
**As a Game owner,** I want to select a term and definition so I can get immediate feedback without refreshing.
**Acceptance criteria:** Correct match turns green and disappears after feedback; incorrect turns red and remains; attempts and progress update.
**Wireframe:** WF-26

### US-24 — See results and replay
**As a Game owner,** I want to see accuracy and replay a saved challenge so I can improve recall.
**Acceptance criteria:** Result shows attempts, correct/incorrect and accuracy; replay uses saved pairs rather than regenerating the same content.
**Wireframe:** WF-27
