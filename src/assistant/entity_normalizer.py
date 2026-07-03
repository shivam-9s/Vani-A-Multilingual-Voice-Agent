"""
==========================================================
VANI ENTITY NORMALIZER
==========================================================

Responsible for:

• Standardizing entity values
• Removing duplicate entities
• Resolving simple ambiguities

This module NEVER extracts entities.
It only cleans extracted entities.

==========================================================
"""


class EntityNormalizer:

    def __init__(self):
        pass

    # ======================================================
    # MAIN NORMALIZER
    # ======================================================

    def normalize(self, entities):

        entities = entities.copy()

        entities = self.normalize_locations(entities)

        entities = self.normalize_ids(entities)

        entities = self.normalize_contact(entities)

        entities = self.remove_duplicates(entities)

        return entities

    # ======================================================
    # LOCATION
    # ======================================================

    def normalize_locations(self, entities):

        if "city" in entities:

            entities["city"] = entities["city"].title()

        if "state" in entities:

            entities["state"] = entities["state"].title()

        if "country" in entities:

            entities["country"] = entities["country"].title()

        return entities

    # ======================================================
    # IDS
    # ======================================================

    def normalize_ids(self, entities):

        id_fields = [

            "order_id",

            "tracking_id",

            "invoice_id",

            "payment_id",

            "complaint_id"

        ]

        for field in id_fields:

            if field in entities:

                entities[field] = entities[field].upper()

        return entities

    # ======================================================
    # CONTACT
    # ======================================================

    def normalize_contact(self, entities):

        if "email" in entities:

            entities["email"] = entities["email"].lower()

        if "phone" in entities:

            entities["phone"] = entities["phone"].replace(" ", "")

        return entities

    # ======================================================
    # REMOVE DUPLICATES
    # ======================================================

    def remove_duplicates(self, entities):

        # Delhi appears in both city and state list

        if (

            "city" in entities

            and

            "state" in entities

        ):

            if entities["city"].lower() == entities["state"].lower():

                # Prefer city

                del entities["state"]

        return entities


# ==========================================================
# TESTING
# ==========================================================

if __name__ == "__main__":

    normalizer = EntityNormalizer()

    tests = [

        {

            "city": "delhi",

            "state": "Delhi"

        },

        {

            "order_id": "ord12345"

        },

        {

            "email": "ABC@GMAIL.COM"

        },

        {

            "phone": "98765 43210"

        },

        {

            "city": "bangalore",

            "state": "karnataka",

            "country": "india"

        }

    ]

    print("=" * 60)
    print("VANI ENTITY NORMALIZER")
    print("=" * 60)

    for sample in tests:

        print("\nInput")

        print(sample)

        print("\nOutput")

        print(normalizer.normalize(sample))

        print("-" * 60)