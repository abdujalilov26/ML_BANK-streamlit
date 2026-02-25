from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel
import joblib

bank_app = FastAPI()

gender_list = ['male']
education_list = ['Bachelor', 'Doctorate', 'High School', 'Master']
ownership_list = ['OTHER', 'OWN', 'RENT', ]
loan_intent_list = ['EDUCATION', 'HOMEIMPROVEMENT', 'MEDICAL', 'PERSONAL', 'VENTURE', ]
previous_list = ['Yes']

model = joblib.load('model (3).pkl')
scaler = joblib.load('scaler (4).pkl')


class PersonSchema(BaseModel):
    person_age: float
    person_gender: str
    person_education: str
    person_income: float
    person_emp_exp: float
    person_home_ownership: str
    loan_amnt: float
    loan_intent: str
    loan_int_rate: float
    loan_percent_income: float
    credit_score: float
    previous_loan_defaults_on_file: str


@bank_app.post('/predict/')
async def predict(person: PersonSchema):
    person_dict = person.dict()

    # Gender
    new_person_gender = person_dict.pop('person_gender')
    person_gender1_0 = [1 if new_person_gender == i else 0 for i in gender_list]

    # Education
    new_person_education = person_dict.pop('person_education')
    person_education1_0 = [1 if new_person_education == i else 0 for i in education_list]

    # Home ownership
    new_home_ownership = person_dict.pop('person_home_ownership')
    home_ownership1_0 = [1 if new_home_ownership == i else 0 for i in ownership_list]

    # Loan intent
    new_loan_intent = person_dict.pop('loan_intent')
    loan_intent1_0 = [1 if new_loan_intent == i else 0 for i in loan_intent_list]

    # Previous defaults
    new_defaults = person_dict.pop('previous_loan_defaults_on_file')
    new_defaults1_0 = [1 if new_defaults == i else 0 for i in previous_list]

    feature = [list(person_dict.values())
               + person_gender1_0
               + person_education1_0
               + home_ownership1_0
               + loan_intent1_0
               + new_defaults1_0]

    scaled_data = scaler.transform(feature)

    pred = model.predict(scaled_data)[0]
    prob = model.predict_proba(scaled_data)[0][1]

    return {
        "approved": bool(pred),
        "probability": round(float(prob), 2)
    }


if __name__ == '__main__':
    uvicorn.run(bank_app, host='127.0.0.1', port=8004)