#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <json-c/json.h>
#include <yaml.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <unistd.h>
#define SOCK_PATH "/var/run/gaveld.sock"
#define MAX_BODY (2*1024*1024)
static int read_file(const char *path,char **out,size_t *len){
 struct stat st;if(stat(path,&st)||!S_ISREG(st.st_mode)||st.st_size<0||st.st_size>MAX_BODY)return -1;
 FILE *f=fopen(path,"rb");if(!f)return -1;char *b=calloc(1,(size_t)st.st_size+1);if(!b){fclose(f);return -1;}
 size_t n=fread(b,1,(size_t)st.st_size,f);fclose(f);if(n!=(size_t)st.st_size){free(b);return -1;}*out=b;*len=n;return 0;
}
static int parse_yaml(const char *data,size_t len,yaml_document_t *doc,yaml_parser_t *parser){
 if(!yaml_parser_initialize(parser))return -1;
 yaml_parser_set_input_string(parser,(const unsigned char*)data,len);
 if(!yaml_parser_load(parser,doc)){yaml_parser_delete(parser);return -1;}
 yaml_node_t *root=yaml_document_get_root_node(doc);
 return root&&root->type==YAML_MAPPING_NODE?0:-1;
}
static int valid_yaml(const char *data,size_t len){
 yaml_parser_t p;yaml_document_t d;if(parse_yaml(data,len,&d,&p))return -1;
 yaml_node_t *root=yaml_document_get_root_node(&d);const char *req[]={"name","description","image","price","rule_msg","rule"};int ok=0;
 size_t i;for(i=0;i<6;i++){int found=0;for(yaml_node_pair_t *it=root->data.mapping.pairs.start;it<root->data.mapping.pairs.top;it++){yaml_node_t *k=yaml_document_get_node(&d,it->key);if(k&&k->type==YAML_SCALAR_NODE&&!strcmp((char*)k->data.scalar.value,req[i]))found=1;}if(!found)break;}ok=(i==6);
 yaml_document_delete(&d);yaml_parser_delete(&p);return ok?0:-1;
}
static json_object *yaml_to_json(const char *data,size_t len){
 yaml_parser_t p;yaml_document_t d;if(parse_yaml(data,len,&d,&p))return json_object_new_object();
 yaml_node_t *root=yaml_document_get_root_node(&d);json_object *item=json_object_new_object();
 for(yaml_node_pair_t *it=root->data.mapping.pairs.start;it<root->data.mapping.pairs.top;it++){
  yaml_node_t *k=yaml_document_get_node(&d,it->key),*v=yaml_document_get_node(&d,it->value);
  if(k&&v&&k->type==YAML_SCALAR_NODE&&v->type==YAML_SCALAR_NODE)
   json_object_object_add(item,(char*)k->data.scalar.value,json_object_new_string((char*)v->data.scalar.value));
 }
 yaml_document_delete(&d);yaml_parser_delete(&p);return item;
}
static int write_all(int fd,const void *buf,size_t len){const char *p=buf;while(len){ssize_t n=write(fd,p,len);if(n<=0)return -1;p+=n;len-=(size_t)n;}return 0;}
static int read_all(int fd,void *buf,size_t len){char *p=buf;while(len){ssize_t n=read(fd,p,len);if(n<=0)return -1;p+=n;len-=(size_t)n;}return 0;}
static char *send_request(const char *op,const char *body,size_t body_len){
 int fd=socket(AF_UNIX,SOCK_STREAM,0);if(fd<0)return NULL;
 struct sockaddr_un addr={.sun_family=AF_UNIX};strncpy(addr.sun_path,SOCK_PATH,sizeof(addr.sun_path)-1);
 if(connect(fd,(struct sockaddr*)&addr,sizeof(addr))){close(fd);return NULL;}
 json_object *req=json_object_new_object();
 json_object_object_add(req,"op",json_object_new_string(op));
 json_object_object_add(req,"flags",json_object_new_string(""));
 json_object_object_add(req,"content_length",json_object_new_int64((int64_t)body_len));
 json_object *env=json_object_new_object();const char *rp=getenv("RULE_PATH");
 if(rp&&*rp)json_object_object_add(env,"RULE_PATH",json_object_new_string(rp));
 json_object_object_add(req,"env",env);
 if(body_len)json_object_object_add(req,"item",yaml_to_json(body,body_len));
 const char *payload=json_object_to_json_string_ext(req,JSON_C_TO_STRING_PLAIN);
 uint32_t n=(uint32_t)strlen(payload),net=htonl(n);
 if(write_all(fd,&net,4)||write_all(fd,payload,n)||(body_len&&write_all(fd,body,body_len))){json_object_put(req);close(fd);return NULL;}
 json_object_put(req);uint32_t rlen;if(read_all(fd,&rlen,4)){close(fd);return NULL;}rlen=ntohl(rlen);
 if(rlen>1024*1024){close(fd);return NULL;}char *out=calloc(1,rlen+1);
 if(!out||read_all(fd,out,rlen)){free(out);close(fd);return NULL;}close(fd);return out;
}
int main(int argc,char **argv){
 if(argc<2){fprintf(stderr,"Usage: %s <cmd> [file]\nCommands: submit <file>, stats, invoice\n",argv[0]);return 1;}
 char *out=NULL;
 if(!strcmp(argv[1],"submit")){
  if(argc!=3){fprintf(stderr,"submit requires a YAML file\n");return 1;}
  char *body=NULL;size_t len=0;if(read_file(argv[2],&body,&len)){perror("read submission");return 1;}
  if(valid_yaml(body,len)){free(body);fprintf(stderr,"YAML missing required keys: name description image price rule_msg rule\n");return 1;}
  out=send_request("submit",body,len);free(body);
 }else if(!strcmp(argv[1],"stats")||!strcmp(argv[1],"invoice"))out=send_request(argv[1],NULL,0);
 else{fprintf(stderr,"Unknown command: %s\n",argv[1]);return 1;}
 if(!out){fprintf(stderr,"No response from gaveld at %s: %s\n",SOCK_PATH,strerror(errno));return 1;}
 puts(out);free(out);return 0;
}
