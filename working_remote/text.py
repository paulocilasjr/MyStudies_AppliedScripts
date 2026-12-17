Tasks 0–3 of E12 timed out and their work is lost. This also stops the whole E12 chain. The quickest reliable fix is to cancel E12 now and resubmit it with 3 days for training. Tasks 4–7 have only run 9 minutes, so cancelling them costs almost nothing.

What happened
Why tasks 0–3 were killed: they had already run for 2 days when their limit was lowered to 1 day. Your cluster gives no grace (OverTimeLimit = 0), so Slurm stopped them right away.
The lesson: lowering an array's limit also changes the tasks that are already running. I should have said that when I suggested shortening limits.
What it means
Tasks 4–7 will be killed around 11:30 am tomorrow. Tasks 8–17 will also be killed at 24 hours, because E12 training needs more than 2 days.
The 8 jobs after E12 training (collect, attacks, privacy, analyze) can never start. They need every training task to succeed, and tasks 0–3 have failed.
Asking the admins to raise the limit is risky: it's Sunday and the cutoff is tomorrow morning. Even if they do it in time, tasks 0–3 still need to run again and the dependencies still need fixing.
How to fix it

1. Save the job details before you cancel. Slurm forgets jobs a few minutes after they end, so do this first:

bash
for j in {23642148..23642156}; do scontrol show job $j; done > e12_jobs_before_cancel.txt
scontrol write batch_script 23642148 e12_train_submitted.sbatch

The first file records each job's script, arguments, resources and dependencies. The second is the exact training script that Slurm ran.

2. Check two things in your training code.

Checkpoints: if it saves them, tasks 0–3 can resume from 2 days in instead of starting over.
Partial outputs: see whether tasks 0–3 left files that a rerun would skip or need deleted first.

3. Cancel the E12 chain. IDs 23642148–23642156 are exactly the 9 E12 jobs from your dependency list. No E08 job is in that range.

bash
scancel {23642148..23642156}

4. Resubmit with --time=3-00:00:00 for training. Use the same script you used for the original chain, and first check that its training time wasn't edited down. If you don't remember how you submitted it, history | grep -i e12 or the Command= lines in the saved file will show you.

If you paste the submit command or script, I'll check it before you run it.

E08: no change needed

Its tasks take 18.4–18.9 hours, which fits the 1-day limit with about 5 hours to spare. With zero grace, a task on a slow node could still be killed, but that margin is comfortable. The throttle change worked, and tasks 12–15 have started. From now on, don't lower the time limit of any job that's already running.

Windows PowerShell 5.1 Copyright (C) Microsoft Corporation. All rights reserved. PS C:\Users\4475918> ssh 4475918@red.moffitt.org 4475918@red.moffitt.org's password: **************************************************************************
Colado · 95 linhas

Nothing of yours is running right now, because two separate things are stuck. In E08, two held tasks block everything after them. In E12, training failed and the rest of the chain can't start.

E08: two held tasks block the rest

Owner tasks 131 and 175 are held (JobHeldAdmin). The 448 "remaining" tasks, finalize and analyze all wait for every owner task to succeed, so these two hold up the rest of E08. The "remaining" array still shows Dependency rather than DependencyNeverSatisfied, which means no owner task has failed. Once these two run, E08 should continue on its own.

JobHeldAdmin means Slurm or an admin put the hold on, not you. This often happens after a node problem: Slurm puts the job back in the queue but holds it. See what happened, then try to release the two tasks:

bash
scontrol show job 23642187_131 | grep -E 'JobState|Reason|Restarts|NodeList'
sacct -j 23642187_131,23642187_175 --format=JobID%16,State,Start,End,NodeList,ExitCode
scontrol release 23642187_131 23642187_175

If the release answers "Access/permission denied", only the admins can lift the hold. You could send them:

Array tasks 23642187_131 and 23642187_175 are in JobHeldAdmin and block the rest of my pipeline. Could you release them, or tell me why they were held?

E12: training failed, so the rest can't start

E12 training has left the queue, and collect and both attack jobs show DependencyNeverSatisfied. That means at least one training task failed. We know tasks 0–3 timed out, and tasks 4–7 were on track to hit the 1-day limit too. The privacy and analyze jobs behind them are stuck as well.

You don't have to redo the whole chain. You can rerun only the training tasks that failed and point the 3 waiting jobs at the new run:

1. Find which tasks failed. Some tasks seem to have ended well before 24 hours, so some may have completed and won't need a rerun.

bash
sacct -j 23642148 -X --format=JobID%16,State,Elapsed,Timelimit

2. Make sure 3 days is enough. Task 0 ran for 2 days 2 hours and still hadn't finished. Its log should show how far it got, for example which epoch. Also check the partition's maximum time limit with sinfo -p red -o "%P %l". There's no grace period, so a task whose limit is too short will be killed again.

3. Rerun the failed tasks with 3 days. Use the same training script and the same array indices, since the index picks each task's configuration:

bash
sbatch --array=<failed tasks, e.g. 0-7>%4 --time=3-00:00:00 <E12 training script>

If you saved e12_train_submitted.sbatch on Dec 13, that file is the exact script. If not, scontrol show job 23642149 | grep -E 'Command|WorkDir' shows where the pipeline's scripts are. Check that the script's #SBATCH lines ask for what the original jobs had: partition red, 8 CPUs, 64G and the GPU. Add anything missing to the sbatch command.

4. Point the waiting jobs at the new run. Only collect and the two attack jobs depend directly on training. Analyze shows Dependency, not DependencyNeverSatisfied, so it doesn't.

bash
NEW=<job ID printed by sbatch>
for j in 23642149 23642150 23642151; do scontrol update JobId=$j Dependency=afterok:$NEW; done

The privacy chain (23642152–23642155) and analyze will then run on their own.

If you paste the sacct output from step 1, I'll write the exact sbatch line.

(base) 4475918@hpctpa3pl0002:~$ scontrol show job 23642187_131 | grep -E 'JobState|Reason|Restarts|NodeList'
ct -j 23642187_131,23642187_175 --format=JobID%16,State,Start,End,NodeList,ExitCode
scontrol release 23642187_131 23642187_175   JobState=PENDING Reason=JobHeldAdmin Dependency=(null)
   Requeue=1 Restarts=1 BatchFlag=2 Reboot=0 ExitCode=0:0
   ReqNodeList=(null) ExcNodeList=(null)
   NodeList=
(base) 4475918@hpctpa3pl0002:~$ sacct -j 23642187_131,23642187_175 --format=JobID%16,State,Start,End,NodeList,ExitCode
           JobID      State               Start                 End        NodeList ExitCode
---------------- ---------- ------------------- ------------------- --------------- --------
    23642187_131    PENDING             Unknown             Unknown   None assigned      0:0
    23642187_175    PENDING             Unknown             Unknown   None assigned      0:0
(base) 4475918@hpctpa3pl0002:~$ scontrol release 23642187_131 23642187_175
23642187_131: Access/permission denied
23642187_175: Access/permission denied
(base) 4475918@hpctpa3pl0002:~$ sacct -j 23642148 -X --format=JobID%16,State,Elapsed,Timelimit
           JobID      State    Elapsed  Timelimit
---------------- ---------- ---------- ----------
      23642148_0    TIMEOUT 2-02:20:22 1-00:00:00
      23642148_1    TIMEOUT 2-02:20:22 1-00:00:00
      23642148_2    TIMEOUT 2-02:20:22 1-00:00:00
      23642148_3    TIMEOUT 2-02:20:22 1-00:00:00
      23642148_4    TIMEOUT 1-00:00:02 1-00:00:00
      23642148_5    TIMEOUT 1-00:00:02 1-00:00:00
      23642148_6    TIMEOUT 1-00:00:02 1-00:00:00
      23642148_7    TIMEOUT 1-00:00:02 1-00:00:00
      23642148_8    TIMEOUT 1-00:00:08 1-00:00:00
      23642148_9    TIMEOUT 1-00:00:08 1-00:00:00
     23642148_10    TIMEOUT 1-00:00:08 1-00:00:00
     23642148_11    TIMEOUT 1-00:00:08 1-00:00:00
     23642148_12    TIMEOUT 1-00:00:25 1-00:00:00
     23642148_13    TIMEOUT 1-00:00:25 1-00:00:00
     23642148_14    TIMEOUT 1-00:00:25 1-00:00:00
     23642148_15    TIMEOUT 1-00:00:25 1-00:00:00
     23642148_16    TIMEOUT 1-00:00:05 1-00:00:00
     23642148_17    TIMEOUT 1-00:00:05 1-00:00:00
(base) 4475918@hpctpa3pl0002:~$ sbatch --array=<failed tasks, e.g. 0-7>%4 --time=3-00:00:00 <E12 training script>
-bash: syntax error near unexpected token newline'
(base) 4475918@hpctpa3pl0002:~$ NEW=<job ID printed by sbatch>
-bash: syntax error near unexpected token newline'
Dependency=after(base) 4475918@hpctpa3pl0002:~$ for j in 23642149 23642150 23642151; do scbId=$j Dependency=afterok:$NEW; done
Job dependency problem for job 23642149
23642150_0-17: Job dependency problem
23642151_0-5: Job dependency problem
(base) 4475918@hpctpa3pl0002:~$
