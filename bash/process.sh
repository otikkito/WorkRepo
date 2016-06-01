#!/bin/bash

ps -aux | awk '{print $1 " " $2 " " $11}'
