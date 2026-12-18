"""Regression cases drawn from the applicant's actual search directions."""
import json
import unittest
from pathlib import Path

from filters import evaluate_job

PROFILE = json.loads((Path(__file__).resolve().parents[1] / 'profile.json').read_text())


class CurrentPreferenceTests(unittest.TestCase):
    def test_relevant_research_and_industry_directions_remain_visible(self):
        cases = [
            ('Postdoc in Quantum Electronic Structure Theory',
             'Develop wavefunction response theory for excited-state quantum dynamics using Python.', 'Southampton, UK'),
            ('Postdoctoral Researcher in Computational Catalysis',
             'Periodic DFT, MLIPs, reaction pathways and GPU workflows for lignin conversion.', 'Finland'),
            ('Postdoctoral Researcher',
             'GROMACS simulations of ribosome-nascent-chain complexes and protein folding with experimental collaborators.', 'Cambridge, UK'),
            ('Postdoc in Soft Matter',
             'Ion transport and electrostatics in charged polymers using molecular dynamics and field theory.', 'Guangzhou, China'),
            ('Application Scientist',
             'Atomistic simulation of molecular electronics; validate materials science workflows with partners.', 'Singapore'),
            ('Computational Chemist',
             'Run DFT and GROMACS simulations on HPC, generating data for machine-learned potentials. ML training provided.', 'Bengaluru, India'),
            ('Scientific Calculations Engineer',
             'Molecular dynamics of confined water in carbon nanotubes using LAMMPS and Python.', 'Paris, France'),
            ('Postdoctoral Researcher in Biomolecular Modelling',
             'Protein modelling, structural bioinformatics and molecular dynamics with GROMACS.', 'Tokyo, Japan'),
            ('Materials Science Applications Scientist',
             'Support users of molecular modelling software and develop tutorials.', 'Hyderabad, India'),
            ('Research Scientist in Computational Chemistry',
             'DFT calculations and molecular dynamics on HPC.', 'Boston, USA'),
        ]
        for title, description, location in cases:
            with self.subTest(title=title):
                match = evaluate_job(dict(title=title, description=description, location=location), PROFILE)
                self.assertTrue(match.matched, match.reasons)

    def test_generic_python_hpc_jobs_need_a_relevant_scientific_problem(self):
        for title, description in [
            ('Scientific Programmer in Federated Machine Learning', 'Python, Linux and HPC for privacy-preserving computer vision.'),
            ('Research Software Engineer', 'Python, Git, C++ and cloud platforms for financial prediction.'),
            ('Postdoctoral Researchers in Geometry and Scientific Computing', 'Numerical analysis, differential equations and Python.'),
        ]:
            with self.subTest(title=title):
                self.assertFalse(evaluate_job(dict(title=title, description=description), PROFILE).matched)

    def test_worldwide_locations_have_equal_scores(self):
        job = dict(title='Computational Chemist', description='DFT, GROMACS and molecular dynamics.')
        expected_score = evaluate_job(dict(job, location=''), PROFILE).score
        for location in (
            'Bengaluru, India', 'Berlin, Germany', 'Boston, USA', 'Toronto, Canada',
            'Tokyo, Japan', 'Guangzhou, China', 'Singapore', 'Sydney, Australia',
            'Auckland, New Zealand', 'Sao Paulo, Brazil', 'Cape Town, South Africa',
            'Nairobi, Kenya', 'Santiago, Chile', 'Riyadh, Saudi Arabia', 'Seoul, South Korea',
        ):
            with self.subTest(location=location):
                match = evaluate_job(dict(job, location=location), PROFILE)
                self.assertTrue(match.matched)
                self.assertEqual(match.score, expected_score)

    def test_learning_interests_are_not_recorded_as_confirmed_skills(self):
        self.assertIn('kinetic monte carlo', PROFILE['method_terms'])
        self.assertIn('mctdh', PROFILE['background_terms'])
        for term in ('lammps', 'amber', 'c++', 'metadynamics', 'machine learning', 'kinetic monte carlo'):
            self.assertNotIn(term, PROFILE['background_terms'])
