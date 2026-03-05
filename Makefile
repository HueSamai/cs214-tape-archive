Command := $(firstword $(MAKECMDGOALS))
Arguments := $(wordlist 2,$(words $(MAKECMDGOALS)),$(MAKECMDGOALS))

build:
	javac -cp lib/stdlib.jar:lib/algs4.jar -d bin/ src/*.java

run:
	java -cp ./bin:lib/stdlib.jar:lib/algs4.jar Khoe noGUI $(Arguments) 

%:: @true
