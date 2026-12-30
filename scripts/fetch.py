"""Reads my activity and languages from GitHub into data/ (never committed)."""
import datetime,json,subprocess
from concurrent.futures import ThreadPoolExecutor as T
def q(s): return json.loads(subprocess.run(['gh','api','graphql','-f','query='+s],capture_output=True,text=True,check=True,timeout=40).stdout)['data']
def yr(y): return q('{user(login:"Jhayrolandero"){contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}'%(y,y))['user']['contributionsCollection']['contributionCalendar']
with T(5) as ex: cals=list(ex.map(yr,range(2022,datetime.date.today().year+1)))
days={d['date']:d for c in cals for w in c['weeks'] for d in w['contributionDays']}
json.dump(sorted(days.values(),key=lambda d:d['date']),open('data/days.json','w'))
repos=[];cur='null'
while 1:
  r=q('{user(login:"Jhayrolandero"){repositories(ownerAffiliations:OWNER,isFork:false,first:100,after:%s){pageInfo{hasNextPage endCursor}nodes{name isPrivate pushedAt defaultBranchRef{name}languages(first:12,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}'%cur)['user']['repositories']
  repos+=r['nodes']
  if not r['pageInfo']['hasNextPage']: break
  cur='"%s"'%r['pageInfo']['endCursor']
json.dump(repos,open('data/repos.json','w'))
