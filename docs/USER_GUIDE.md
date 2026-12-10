# User guide

## Create an account and sign in

Open the home page and use Register. After creating an account, sign in with the chosen username and password. Use the password reset pages if the account's email configuration allows delivery; the default local email backend writes messages to the server console.

## Start a quiz

Browse categories, choose a category, then select a subcategory, difficulty, and question count between 1 and 50. Submit the form to prepare the questions. Answer choices are sent with the quiz form; submit once to finish the attempt.

## Review results

The results page summarizes the score and answers. Quiz history lists completed and ongoing attempts. A review page shows saved answers and explanations. Retake and continue actions submit POST forms and only work for the signed-in user's attempt.

## Profile and analytics

From Profile, update account details, bio, avatar, or password. The profile and quiz history pages show personal activity and score summaries. Uploaded avatar images are limited to 5 MB and resized to a maximum dimension of 300 pixels.

## Feedback

The app offers per-user feedback on a question and a separate helpfulness action attached to an answer. The answer-helpfulness action is limited to an answer in the current user's attempt. The JSON question-feedback actions accept an existing question ID and validate the feedback fields; they do not require a prior answer. Do not submit private information in free-text feedback.

## Report an issue

Use the repository's private security reporting guidance for vulnerabilities. For ordinary bugs, include the page, expected behavior, actual behavior, and steps to reproduce without posting passwords or personal data.
