# Build log

## Prompt 1

"create a plan to create the vibe code dashboard"

The first plan identified four required MovieLens questions, Streamlit controls, verification, and deployment. During implementation, inspection of the actual CSV showed snake_case `movie_id` and `user_id` columns (rather than the assignment's camelCase names), 100,000 rating rows, and 30 rows with no release year.

## Prompt 2

"implement the plan"

The first implementation uses one Streamlit app with pandas aggregations and Altair charts. Genre breakdown counts unique movies per listed genre. Genre satisfaction averages rating events. The release-year filter keeps missing-year rows only at the full range. The top-five control compares minimum rating counts of 50 and 150.

The first app run exposed an outdated Streamlit width option, which was changed to `width="stretch"`. A separate CSV-only calculation confirmed the top-five lists at both 50 and 150 ratings, 1,682 unique movies, 725 drama movies, and 30 missing release years. The four charts and both controls rendered without an app exception.

## Prompt 3

"this is extremely basic, add more color and effort into it"

The dashboard gained a dark cinema palette, a title banner, three summary metrics, more deliberate chart colors, and clearer section hierarchy. Streamlit's app test rendered four charts and all three metrics, and ran both controls without an exception. A local server started successfully, but browser screenshot inspection was unavailable because this environment has no installed Chrome binary.

## Prompt 4

"get it up to the requirenm,ents from before and have it prepared for a push, but do not push"

I checked the assignment against the app, confirmed all four chart questions and both controls, and documented the correct Community Cloud entry point for this larger repository. I kept deployment and public URL checks for after the requested push.
