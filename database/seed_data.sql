-- ============================================================
-- StudyGram Seed Data
-- Run AFTER schema.sql to populate branches, topics and communities.
-- ============================================================

-- Academic Branches / Domains
INSERT IGNORE INTO domains (name, description) VALUES
('Computer Science and Engineering',   'Software, algorithms, AI, ML, networking and systems'),
('Electronics and Communication',      'Signals, circuits, embedded systems, VLSI and communications'),
('Mechanical Engineering',             'Thermodynamics, design, manufacturing and fluid mechanics'),
('Civil Engineering',                  'Structures, surveying, construction and environmental studies'),
('Other',                              'Other academic branches and interdisciplinary studies');

-- Subject Topics (linked to Computer Science)
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Python',                       id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Java',                         id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Data Structures and Algorithms', id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'DBMS',                         id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Operating Systems',            id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Artificial Intelligence',      id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Machine Learning',             id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Computer Networks',            id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Web Development',              id FROM domains WHERE name='Computer Science and Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Cloud Computing',              id FROM domains WHERE name='Computer Science and Engineering';

-- Subject Topics (linked to Electronics)
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Digital Logic Design',         id FROM domains WHERE name='Electronics and Communication';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Embedded Systems',             id FROM domains WHERE name='Electronics and Communication';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Signals and Systems',          id FROM domains WHERE name='Electronics and Communication';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'VLSI Design',                  id FROM domains WHERE name='Electronics and Communication';

-- Subject Topics (linked to Mechanical)
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Thermodynamics',               id FROM domains WHERE name='Mechanical Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'CAD and Design',               id FROM domains WHERE name='Mechanical Engineering';

-- Subject Topics (linked to Civil)
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Structural Analysis',          id FROM domains WHERE name='Civil Engineering';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Surveying',                    id FROM domains WHERE name='Civil Engineering';

-- General Topics
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Mathematics',                  id FROM domains WHERE name='Other';
INSERT IGNORE INTO topics (name, domain_id) SELECT 'Aptitude and Reasoning',       id FROM domains WHERE name='Other';

-- Default Branch Communities (auto-join on registration)
INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'CSE Students Community', 'Default community for all Computer Science and Engineering students.', id, 1
FROM domains WHERE name='Computer Science and Engineering';

INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'ECE Students Community', 'Default community for all Electronics and Communication students.', id, 1
FROM domains WHERE name='Electronics and Communication';

INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'Mechanical Students Community', 'Default community for all Mechanical Engineering students.', id, 1
FROM domains WHERE name='Mechanical Engineering';

INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'Civil Students Community', 'Default community for all Civil Engineering students.', id, 1
FROM domains WHERE name='Civil Engineering';

-- Topic-Based Learning Communities (open to all branches)
INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'Python Programmers Hub', 'Short video explanations, tips, and projects for Python learners.', id, 0
FROM domains WHERE name='Computer Science and Engineering';

INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'DSA Study Group', 'Visual explanations of data structures and algorithms for placements and competitive coding.', id, 0
FROM domains WHERE name='Computer Science and Engineering';

INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'AI and ML Learners', 'Concept videos on neural networks, regression, classification, NLP and computer vision.', id, 0
FROM domains WHERE name='Computer Science and Engineering';

INSERT IGNORE INTO communities (name, description, domain_id, is_branch_default)
SELECT 'DBMS and SQL Hub', 'Short videos on database design, normalization, SQL queries and NoSQL.', id, 0
FROM domains WHERE name='Computer Science and Engineering';
