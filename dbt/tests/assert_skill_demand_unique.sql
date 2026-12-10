select role_family, skill
from {{ ref('mart_skill_demand') }}
group by role_family, skill
having count(*) > 1
