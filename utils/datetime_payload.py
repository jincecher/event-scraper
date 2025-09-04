def dt_payload(event, event_id,input_city):
    return [{
    "eventId": event_id,
    "createdBy": 1,
    "eventVenue": {
      "id": 0,
      "venueName": event.get('location',''),
      "venueDescription": "",
      "status": "ACTIVE",
      "contactName": "",
      "contactNumber": "",
      "contactDesignation": "",
      "eventIsPublic": True
    },
    "venueAddress": {
      "id": 0,
      "cityId": 1,
      "cityName": input_city,
      "addressLine1": "",
      "addressLine2": "",
      "status": "ACTIVE",
      "venueTag": ""
    },
    "venueSchedules": [
      {
        "id": 0,
        "eventDuration": 0,
        "eventStartDateTime": event.get('date'),
        "eventEndDateTime": event.get('date')
      }
    ]
  }]


