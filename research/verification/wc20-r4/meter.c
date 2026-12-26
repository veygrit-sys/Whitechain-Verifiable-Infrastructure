#include <sys/wait.h>
#include <sys/resource.h>
#include <unistd.h>
#include <stdio.h>
#include <time.h>
int main(int n,char** a){
 struct timespec t,u;struct rusage r;int s;
 clock_gettime(CLOCK_MONOTONIC,&t);
 pid_t p=fork();if(p<0)return 1;if(!p){execvp(a[1],a+1);_exit(127);}
 if(wait4(p,&s,0,&r)!=p||s)return 2;
 clock_gettime(CLOCK_MONOTONIC,&u);
 fprintf(stderr,"%.6f %ld\n",(u.tv_sec-t.tv_sec)*1000.+(u.tv_nsec-t.tv_nsec)/1e6,r.ru_maxrss);
}
