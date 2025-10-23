from dataclasses import dataclass
import numpy as np
import pandas as pd
from pathlib import Path
from .text_preprocessor import TextPreprocessor

@dataclass
class Company:
    id: int
    name: str
    description: str | None = None
    industries: list | None = None
    specialities: list | None  = None
    size: int = 0
    state: str = ""
    country: str = ""
    city: str = ""
    zip_code: str = ""
    address: str = ""
    url: str = ""

    def __str__(self):
        return f"Company ID: {self.id}, Name: {self.name}, Industries: {self.industries}, Specialities: {self.specialities}, Description: {self.description}"

class CompanyDataProcessor:
    textPreprocessor = TextPreprocessor()

    async def read(self) -> dict[int, Company]:
        companies : dict[int, Company] = {}

        path_prefix = Path("backend").joinpath("data_processor").joinpath("data")

        company_data = pd.read_csv(path_prefix.joinpath("companies.csv"))
        industries_data = pd.read_csv(path_prefix.joinpath("company_industries.csv"))
        specialities_data = pd.read_csv(path_prefix.joinpath("company_specialities.csv"))

        # fill in the companies
        for row in company_data.itertuples():
            company = Company(
                id=row.company_id,
                name= row.name if str(row.name) != 'nan' else "",
                description=self.textPreprocessor.preprocess_text(row.description) if isinstance(row.description, str) else None,
                industries=list(),
                specialities=list(),
                size=row.company_size if not np.isnan(row.company_size) else None,
                state=row.state,
                country=row.country,
                city=row.city,
                zip_code=row.zip_code,
                address=row.address,
                url=row.url,
            )
            companies[int(row.company_id)] = company

        # fill in the industries
        for row in industries_data.itertuples():
            if isinstance(row.industry, str) and int(row.company_id) in companies:
                companies[int(row.company_id)].industries.append(self.textPreprocessor.preprocess_text(row.industry)) 

        # fill in the specialities
        for row in specialities_data.itertuples():
            if isinstance(row.speciality, str) and int(row.company_id) in companies:
                companies[int(row.company_id)].specialities.append(self.textPreprocessor.preprocess_text(row.speciality))

        return companies