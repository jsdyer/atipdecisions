export default {
  "title": "ATIP Decision Lens",
  "intro": "What happened when someone challenged a late reply or a refusal to release federal records? Search selected decisions by Canada’s Information Commissioner.",
  "eyebrow": "ACCESS TO INFORMATION AND PRIVACY (ATIP) / FEDERAL ACCESS DECISIONS",
  "accent": "#45667d",
  "tint": "#e3edf4",
  "method": [
    "ATIP stands for Access to Information and Privacy. This index covers selected federal access decisions. To find summaries of completed requests, use ATIP Records Explorer below. The Commissioner publishes only some reports, so counts cannot measure a department’s complaint rate. The linked quarterly statistics cover a broader set of complaints.",
    "The listing date comes from the public index. A decision date appears only when the final report index supplies a matching date. CoolCode uses keywords to suggest issues and looks for specific finding phrases in summaries. An unclassified summary can still have a clear ruling in the original report.",
    "Some listings have a summary without a direct report link. For those, the official search uses the published file number or title. The CSV separates these searches from document links."
  ],
  "id": "atipdecisions",
  "explorer-title": "Find a decision",
  "cadence": "Weekly automated collection. Source dates and capture dates are shown separately.",
  "facets": [
    {
      "key": "institutions",
      "label": "Institution"
    },
    {
      "key": "year",
      "label": "Listing year"
    },
    {
      "key": "issues",
      "label": "Issue / Act section"
    },
    {
      "key": "outcome",
      "label": "Finding in summary"
    }
  ],
  "columns": [
    {
      "key": "title",
      "label": "Published decision"
    },
    {
      "key": "institution",
      "label": "Institution"
    },
    {
      "key": "listing_date",
      "label": "Listing date"
    },
    {
      "key": "decision_date",
      "label": "Decision date"
    },
    {
      "key": "outcome",
      "label": "Finding"
    },
    {
      "key": "issues",
      "label": "Issues / Act sections"
    }
  ],
  "related": [
    {
      "label": "ATIP Records Explorer",
      "url": "https://coolcode.ca/atip/"
    },
    {
      "label": "ATIP Metrics",
      "url": "https://coolcode.ca/atipmetrics/"
    },
    {
      "label": "The Briefing Room",
      "url": "https://coolcode.ca/briefings/"
    }
  ]
};
