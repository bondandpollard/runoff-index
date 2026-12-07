{
  PROGRAM   : create_index.pas

  PURPOSE   : Format a list of words and page numbers as a book index.
              The output text file can then be used as input by the RUNOFF program to produce a fully formatted
              set of index pages for a book.
            
              Example (simplified)
              input:
                C 1
                C 2
                C 3
                C 99
                Pascal 101
                Pascal 102
                Pascal 112
                Pascal 113
                Pascal 114
              
              output:
                C 1-3, 99
                Pascal 101, 102, 112 - 114
              
              
              The original Pascal program was written by Ian Bond in September 1987 when he was working as a programmer for Manchester Polytechnic,
              Computer Services Dept., John Dalton Extension Building, Oxford Road, Manchester.
              The program ran on the Prime mini computer, PRIMOS operating system.
              Ian kept a copy of the program on listing paper for 39 years, before converting it to run on the Free Pascal IDE on Windows.
            
  AUTHOR    : Ian Bond
  DATE      : 7 December 2026
              
}
PROGRAM create_index (INPUT,OUTPUT);

CONST
    F = 2;
    Y = 65;
    Z = 30;

VAR
    input_buffer :STRING[Y];
    ref_no_store :ARRAY[1..Z] OF INTEGER;
    key, next_key : STRING[Y];
    input_file, output_file :TEXT;

PROCEDURE head;
BEGIN
    WRITELN(output_file,'.FILE INDEX.RUNO');
    WRITELN(output_file,'.PAGEN 16');
    WRITELN(output_file,'.COLUMNS 2');
    WRITELN(output_file,'.SM 12');
    WRITELN(output_file,'.CM 10');
END; {head}

PROCEDURE initialize;
BEGIN
    ASSIGN(input_file,'INDEX.SRTD');
    RESET(input_file);

    ASSIGN(output_file,'INDEX.RUNI');
    REWRITE(output_file);
    
    head;
END;

PROCEDURE terminate;
BEGIN
    CLOSE(input_file);
    CLOSE(output_file);
END;

PROCEDURE init_ref;
VAR
    l :INTEGER;
BEGIN
    FOR l := 1 TO Z DO
        ref_no_store[l] := 0;
END;

FUNCTION KEYLEN :INTEGER;
VAR
    temp :STRING[Y];
    len,x :INTEGER;
    numeric :BOOLEAN;
BEGIN
    len := LENGTH(input_buffer);
    temp := input_buffer;
    numeric := TRUE;
    x := len;
    REPEAT
        IF (temp[x] >= '0') AND (temp[x] <= '9') THEN
        BEGIN
            x := x-1;
        END
        ELSE
            numeric := FALSE;
    UNTIL (x < 1) OR (numeric = FALSE);
    KEYLEN := x;
END;

PROCEDURE store_key;
VAR
    len :INTEGER;
BEGIN
    len := KEYLEN;
    key := COPY(input_buffer,1,len);
END;

PROCEDURE store_next_key;
VAR
    len :INTEGER;
BEGIN
    len := KEYLEN;
    next_key := COPY(input_buffer,1,len);
END;

FUNCTION POWER10 (e :INTEGER) :INTEGER;
VAR
    l,m :INTEGER;
BEGIN
    IF e = 0 THEN
        POWER10 := 1
    ELSE
    BEGIN
        m := 1;
        FOR l := 1 TO e DO
            m := m*10;
        POWER10 := m;
    END;
END;

PROCEDURE store_ref (posn :INTEGER);
VAR
    len1,len2,no_digits,ref_no,l,m,pwr :INTEGER;
    temp :STRING[Y];
    temp_ref :ARRAY[1..Y] OF CHAR;
BEGIN
    len1 := KEYLEN +1;
    len2 := LENGTH(input_buffer);
    temp := COPY(input_buffer,len1,len2);
    temp_ref := temp;
    no_digits := (len2 - len1) +1;
    ref_no := 0;
    FOR l := no_digits DOWNTO 1 DO
    BEGIN
        m := no_digits-l;
        pwr := POWER10(m);
        ref_no := ref_no + ((ORD(temp_ref[l])-ORD('0'))*pwr);
    END;
    ref_no_store[posn] := ref_no;
END;

PROCEDURE read_record;
BEGIN
    READLN(input_file,input_buffer);
END;

PROCEDURE sort_ref_nos (x :INTEGER);
VAR
    p1,p2,old_p1 :INTEGER;
BEGIN
    FOR p1 :=1 TO x-1 DO
    BEGIN
        FOR p2 := p1+1 TO x DO
        BEGIN
            IF ref_no_store[p1] > ref_no_store[p2] THEN
            BEGIN
                old_p1 := ref_no_store[p1];
                ref_no_store[p1] := ref_no_store[p2];
                ref_no_store[p2] := old_p1;
            END;
        END;
    END;
END; {sort_ref_nos}

PROCEDURE wr_ref (x :INTEGER);
BEGIN
    WRITE(output_file,ref_no_store[x]:F);
END; {wr_ref}

PROCEDURE process_key (no_in_list :INTEGER);
VAR
    no_in_seq,p :INTEGER;
BEGIN
    sort_ref_nos(no_in_list);
    WRITELN(output_file,'.PARAGRAPH -5');
    WRITE(output_file,key);
    no_in_seq := 0;
    p :=1;
    wr_ref(p);
    p := p+1;
    WHILE p <= no_in_list DO
    BEGIN
        IF ref_no_store[p] > ref_no_store[p-1] THEN
        BEGIN
            IF ref_no_store[p] = ref_no_store[p-1]+1 THEN
                no_in_seq := no_in_seq+1
            ELSE
            BEGIN
                IF no_in_seq >= 2 THEN
                BEGIN
                    WRITE(output_file,' - ');
                    wr_ref(p-1);
                    no_in_seq := 0;
                    WRITE(output_file,', ');
                    wr_ref(p);
                END
                ELSE
                BEGIN
                    IF no_in_seq = 1 THEN
                    BEGIN
                        WRITE(output_file,', ');
                        wr_ref(p-1);
                        no_in_seq := 0;
                        WRITE(output_file,', ');
                        wr_ref(p);
                    END
                    ELSE
                    BEGIN
                        WRITE(output_file,', ');
                        wr_ref(p);
                    END;
                END;
            END;
        END;
        p := p+1;
    END;
    IF no_in_seq > 0 THEN
    BEGIN
        IF no_in_seq >= 2 THEN
            WRITE(output_file,' - ')
        ELSE
            WRITE(output_file,', ');
        wr_ref(p-1);
    END;
    WRITELN(output_file);
END;

PROCEDURE process_body;
VAR
    p :INTEGER;
    change_of_key :BOOLEAN;
BEGIN
    IF NOT EOF(input_file) THEN
    BEGIN
        read_record;
        store_key;
        change_of_key := FALSE;
        init_ref;
        p := 1;
        store_ref(p);
        REPEAT
            REPEAT
                read_record;
                store_next_key;
                IF next_key = key THEN
                BEGIN
                    p := p+1;
                    store_ref(p);
                END
                ELSE
                    change_of_key := TRUE;
            UNTIL (change_of_key) OR (EOF(input_file));
            process_key(p);
            IF NOT EOF(input_file ) THEN
            BEGIN
                key := next_key;
                change_of_key := FALSE;
                init_ref;
                p := 1;
                store_ref(p);
            END;
        UNTIL EOF(input_file);
    END;
END;

BEGIN {main control}
    initialize;
    process_body;
    terminate;
END.
