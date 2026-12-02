#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <grp.h>
#include <json-c/json.h>
#include <yaml.h>
#include <pwd.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <unistd.h>
#define SOCK_PATH "/var/run/gaveld.sock"
#define DEFAULT_INI "/opt/gavel/.config/php/php.ini"
#define SUBMIT_DIR "/opt/gavel/submission"
#define MAX_JSON 65536
#define MAX_BODY (2*1024*1024)
static int rd(int fd,void *buf,size_t n){char *p=buf;while(n){ssize_t r=read(fd,p,n);if(r<=0)return -1;p+=r;n-=(size_t)r;}return 0;}
static int wr(int fd,const void *buf,size_t n){const char *p=buf;while(n){ssize_t r=write(fd,p,n);if(r<=0)return -1;p+=r;n-=(size_t)r;}return 0;}
static void respond(int fd,const char *s){uint32_t n=htonl((uint32_t)strlen(s));wr(fd,&n,4);wr(fd,s,strlen(s));}
static int peer_allowed(int fd){
 struct ucred c;socklen_t n=sizeof(c);if(getsockopt(fd,SOL_SOCKET,SO_PEERCRED,&c,&n))return 0;
 struct passwd *pw=getpwuid(c.uid);struct group *gr=getgrnam("gavel-seller");if(!pw||!gr)return 0;
 int count=16;gid_t groups[16];if(getgrouplist(pw->pw_name,pw->pw_gid,groups,&count)<0)return c.gid==gr->gr_gid;
 for(int i=0;i<count;i++)if(groups[i]==gr->gr_gid)return 1;return c.gid==gr->gr_gid;
}
static int yaml_value(const char *data,size_t len,const char *key,char *out,size_t cap){
 yaml_parser_t p;yaml_document_t d;if(!yaml_parser_initialize(&p))return -1;yaml_parser_set_input_string(&p,(const unsigned char*)data,len);
 if(!yaml_parser_load(&p,&d)){yaml_parser_delete(&p);return -1;}yaml_node_t *root=yaml_document_get_root_node(&d);int found=0;
 if(root&&root->type==YAML_MAPPING_NODE)for(yaml_node_pair_t *it=root->data.mapping.pairs.start;it<root->data.mapping.pairs.top;it++){
  yaml_node_t *k=yaml_document_get_node(&d,it->key),*v=yaml_document_get_node(&d,it->value);
  if(k&&v&&k->type==YAML_SCALAR_NODE&&v->type==YAML_SCALAR_NODE&&!strcmp((char*)k->data.scalar.value,key)){snprintf(out,cap,"%s",(char*)v->data.scalar.value);found=1;break;}
 }
 yaml_document_delete(&d);yaml_parser_delete(&p);return found?0:-1;
}
static int yaml_valid(const char *data,size_t len,char *rule,size_t cap){
 const char *keys[]={"name","description","image","price","rule_msg","rule"};char tmp[2048];
 for(int i=0;i<6;i++)if(yaml_value(data,len,keys[i],tmp,sizeof(tmp)))return -1;
 if(yaml_value(data,len,"rule",rule,cap)||strlen(rule)>1024)return -1;return 0;
}
static int php_safe_run(const char *rule,json_object *env,char *output,size_t cap){
 char ini[4096];snprintf(ini,sizeof(ini),"%s",DEFAULT_INI);json_object *p=NULL;
 if(env&&json_object_object_get_ex(env,"RULE_PATH",&p)&&json_object_is_type(p,json_type_string)){
  const char *candidate=json_object_get_string(p);struct stat st;
  if(candidate&&*candidate&&!stat(candidate,&st)&&S_ISREG(st.st_mode)&&!access(candidate,R_OK))snprintf(ini,sizeof(ini),"%s",candidate);
 }
 int fds[2];if(pipe(fds))return -1;pid_t pid=fork();if(pid<0){close(fds[0]);close(fds[1]);return -1;}
 if(pid==0){dup2(fds[1],1);dup2(fds[1],2);close(fds[0]);close(fds[1]);execl("/usr/bin/php","php","-n","-c",ini,"-d","display_errors=1","-r",rule,(char*)NULL);_exit(127);}
 close(fds[1]);size_t used=0;ssize_t n;while(used+1<cap&&(n=read(fds[0],output+used,cap-used-1))>0)used+=(size_t)n;output[used]='\0';close(fds[0]);
 int status=0;waitpid(pid,&status,0);return WIFEXITED(status)&&WEXITSTATUS(status)==0?0:-1;
}
static void handle(int fd){
 if(!peer_allowed(fd)){respond(fd,"Permission denied: caller is not a member of gavel-seller.");return;}
 uint32_t net;if(rd(fd,&net,4))return;uint32_t jlen=ntohl(net);if(!jlen||jlen>MAX_JSON){respond(fd,"Invalid request header.");return;}
 char *buf=calloc(1,jlen+1);if(!buf||rd(fd,buf,jlen)){free(buf);return;}json_object *req=json_tokener_parse(buf);free(buf);if(!req){respond(fd,"Invalid JSON request.");return;}
 json_object *opj=NULL,*lenj=NULL,*env=NULL;json_object_object_get_ex(req,"op",&opj);json_object_object_get_ex(req,"content_length",&lenj);json_object_object_get_ex(req,"env",&env);
 const char *op=opj?json_object_get_string(opj):"";int64_t blen=lenj?json_object_get_int64(lenj):0;
 if(blen<0||blen>MAX_BODY){json_object_put(req);respond(fd,"Invalid content length.");return;}
 char *body=NULL;if(blen){body=calloc(1,(size_t)blen+1);if(!body||rd(fd,body,(size_t)blen)){free(body);json_object_put(req);return;}}
 if(!strcmp(op,"submit")){
  char rule[2048]={0},output[8192]={0};
  if(!body||yaml_valid(body,(size_t)blen,rule,sizeof(rule)))respond(fd,"YAML missing required keys: name description image price rule_msg rule");
  else if(php_safe_run(rule,env,output,sizeof(output))){char msg[9000];snprintf(msg,sizeof(msg),"Illegal rule or sandbox violation.\n%s",output);respond(fd,msg);}
  else{
   unsigned char r[8];FILE *ur=fopen("/dev/urandom","rb");if(!ur||fread(r,1,8,ur)!=8){if(ur)fclose(ur);respond(fd,"Could not allocate submission id.");}
   else{fclose(ur);char path[256];snprintf(path,sizeof(path),SUBMIT_DIR "/%02x%02x%02x%02x%02x%02x%02x%02x.yaml",r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7]);FILE *f=fopen(path,"wb");if(!f)respond(fd,"Could not save submission.");else{fwrite(body,1,(size_t)blen,f);fclose(f);chmod(path,0640);respond(fd,"Item submitted for review in next auction");}}
  }
 }else if(!strcmp(op,"stats"))respond(fd,"=================== GAVEL AUCTION DASHBOARD ===================\n\n[Active Auctions]\nID   Item Name                      Current Bid   Ends In\n1    Haunted Quill                  100           23:59\n2    Goblet of Slight Insight       250           23:59\n3    One-Way Portal Key              500           23:59");
 else if(!strcmp(op,"invoice"))respond(fd,"{\"status\":\"err\",\"msg\":\"Cannot open log\"}");
 else respond(fd,"Unknown operation.");
 free(body);json_object_put(req);
}
int main(void){
 signal(SIGCHLD,SIG_IGN);unlink(SOCK_PATH);int s=socket(AF_UNIX,SOCK_STREAM,0);if(s<0){perror("socket");return 1;}
 struct sockaddr_un a={.sun_family=AF_UNIX};strncpy(a.sun_path,SOCK_PATH,sizeof(a.sun_path)-1);
 if(bind(s,(struct sockaddr*)&a,sizeof(a))||listen(s,16)){perror("bind/listen");return 1;}
 struct group *g=getgrnam("gavel-seller");if(!g||chown(SOCK_PATH,0,g->gr_gid)||chmod(SOCK_PATH,0660)){perror("socket permissions");return 1;}
 for(;;){int c=accept(s,NULL,NULL);if(c<0){if(errno==EINTR)continue;sleep(1);continue;}pid_t p=fork();if(p==0){close(s);signal(SIGCHLD,SIG_DFL);handle(c);close(c);_exit(0);}close(c);}
}
