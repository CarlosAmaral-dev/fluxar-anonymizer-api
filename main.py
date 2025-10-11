from flask import Flask, request, jsonify
from dotenv import load_dotenv
import pandas as pd
import os
from argon2 import PasswordHasher
import gspread
from oauth2client.service_account import ServiceAccountCredentials
load_dotenv()

filename = os.getenv('FILENAME')
scopes = os.getenv('SCOPES').split(',')

creads = ServiceAccountCredentials.from_json_keyfile_name(
    filename,
    scopes 
    )

client = gspread.authorize(creads)


app = Flask(__name__)


#-------------------------------Empresa----------------



@app.route('/cnpj', methods=['POST'])
def cnpj():
    dados = request.json
    cnpj = dados.get('cnpj')
    
    if cnpj is None:
        return jsonify(False)
    
    #CNPJ
    planilha_completa_cnpj = client.open_by_key(os.getenv('ID_CNPJ')) 
    planilha_cnpj = planilha_completa_cnpj.get_worksheet(0)
    dados_cnpj = planilha_cnpj.get_all_records()
    df_cnpj = pd.DataFrame(dados_cnpj)
    tamanho_cnpj = len(df_cnpj) + 2

    #CNPJ anom
    planilha_completa_cnpj_anom = client.open_by_key(os.getenv('ID_CNPJ_ANOM'))
    planilha_cnpj_anom = planilha_completa_cnpj_anom.get_worksheet(0)

    #Registro
    resp = 'CNPJ_' + str(tamanho_cnpj).zfill(4)
    
    planilha_cnpj.update_cell(row = tamanho_cnpj, col = 1, value = str(cnpj))
    planilha_cnpj_anom.update_cell(row = tamanho_cnpj, col = 1, value = resp)

    return jsonify(True)



ph = PasswordHasher()


@app.route('/empresa/cadastro', methods=['POST'])
def empresa_cadastro():
    dados = request.json
    email = dados.get('email')
    senha = dados.get('senha')

    if senha is None or email is None:
        return jsonify(False)
    

    #Email
    planilha_completa_email = client.open_by_key(os.getenv('ID_EMPRESA_CADASTRO'))
    planilha_email = planilha_completa_email.get_worksheet(0)
    dados_email = planilha_email.get_all_records()
    df_email = pd.DataFrame(dados_email)
    tamanho = len(df_email) + 2

    #Email anom
    planilha_completa_email_anom = client.open_by_key(os.getenv('ID_EMPRESA_CADASTRO_ANOM'))
    planilha_email_anom = planilha_completa_email_anom.get_worksheet(0)

    #Registro
    hash_senha = ph.hash(senha)
    resp = 'Empre_Email_' + str(tamanho).zfill(4)

    planilha_email.update_cell(row = tamanho, col = 1, value = str(email))
    planilha_email.update_cell(row = tamanho, col = 2, value = str(hash_senha))

    planilha_email_anom.update_cell(row = tamanho, col = 1, value = resp)
    planilha_email_anom.update_cell(row = tamanho, col = 2, value = str(hash_senha))


    return jsonify(hash_senha)

@app.route('/empresa/login', methods=['POST'])
def empresa_verificar():
    dados = request.json
    email = dados.get('email')
    senha = dados.get('senha')

    if senha is None or email is None:
        return jsonify(False)
    

    #Email
    planilha_completa_email = client.open_by_key(os.getenv('ID_EMPRESA_CADASTRO'))
    planilha_email = planilha_completa_email.get_worksheet(0)
    dados_email = planilha_email.get_all_records()
    df_email = pd.DataFrame(dados_email)


    posicao = None

    for indice, row in df_email.iterrows():
        if row['email'] == str(email):
            posicao = indice + 2
            break

    if posicao == None:
        return jsonify(False)

    if ph.verify(planilha_email.cell(posicao, 2).value, str(senha)):
        return jsonify(True)
    else:
        return jsonify(False)


    
@app.route('/empresa/telefone', methods=['POST'])
def empresa_telefone():
    dados = request.json
    telefone = dados.get('telefone')

    if telefone is None:
        return jsonify(False)
    
    #Telefone
    planilha_completa_tel = client.open_by_key(os.getenv('ID_EMPRESA_TELEFONES'))
    planilha_tel = planilha_completa_tel.get_worksheet(0)
    dados_tel = planilha_tel.get_all_records()
    df_telefone = pd.DataFrame(dados_tel)
    tamanho = len(df_telefone) + 2

    #Telefone Anom
    planilha_completa_tel_anom = client.open_by_key(os.getenv('ID_EMPRESA_TELEFONES_ANOM'))
    planilha_tel_anom = planilha_completa_tel_anom.get_worksheet(0)
    

    resp = 'Empre_Tel_' + str(tamanho).zfill(4)

    planilha_tel.update_cell(row = tamanho, col = 1, value = str(telefone))
    planilha_tel_anom.update_cell(row = tamanho, col = 1, value = resp)

    return jsonify(True)


#-----------------------------------Alterar---------------------------------


@app.route('/empresa/alterar-cnpj', methods=['POST'])
def empresa_alterar_cnpj():
    dados = request.json
    cnpjVelho = dados.get('cnpjVelho')
    cnpjNovo = dados.get('cnpjNovo')

    if cnpjVelho is None or cnpjNovo is None:
        return jsonify(False)
    
    #CNPJ
    planilha_completa_cnpj = client.open_by_key(os.getenv('ID_CNPJ')) 
    planilha_cnpj = planilha_completa_cnpj.get_worksheet(0)
    dados_cnpj = planilha_cnpj.get_all_records()
    df_cnpj = pd.DataFrame(dados_cnpj)

    
    posicao = None

    for indice, row in df_cnpj.iterrows:
        if row['cnpj'] == str(cnpjVelho):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)

    planilha_cnpj.update_cell(row = posicao, col = 1, value = str(cnpjNovo))

    return jsonify(True)


@app.route('/empresa/alterar-email', methods=['POST'])
def empresa_alterar_email():
    dados = request.json
    emailVelho = dados.get('emailVelho')
    emailNovo = dados.get('emailNovo')

    if emailNovo is None or emailVelho is None:
        return jsonify(False)
    
    #Email
    planilha_completa_email = client.open_by_key(os.getenv('ID_EMPRESA_EMAIL'))
    planilha_email = planilha_completa_email.get_worksheet(0)
    dados_email = planilha_email.get_all_records()
    df_email = pd.DataFrame(dados_email)
    
    posicao = None
    
    for indice, row in df_email.iterrows:
        if row['email'] == str(emailVelho):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_email.update_cell(row = posicao, col = 1, value = str(emailNovo))
    

    return jsonify(True)

@app.route('/empresa/alterar-senha', methods=['POST'])
def empresa_alterar_senha():
    dados = request.json
    senhaVelha = dados.get('senhaVelha')
    senhaNova = dados.get('senhaNova')

    if senhaNova is None or senhaVelha is None:
        return jsonify(False)
    
    #Senha
    planilha_completa_senha = client.open_by_key(os.getenv('ID_EMPRESA_CADASTRO'))
    planilha_senha = planilha_completa_senha.get_worksheet(0)
    dados_senha = planilha_senha.get_all_records()
    df_senha = pd.DataFrame(dados_senha) 


    posicao = None

    for indice, row in df_senha.iterrows():
        if ph.verify(row['senha'], str(senhaVelha)):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_senha.update_cell(row = posicao, col = 2, value = ph.hash(senhaNova))

    return jsonify(ph.hash(senhaNova))


@app.route('/empresa/alterar-telefone', methods=['POST'])
def empresa_alterar_telefone():
    dados = request.json
    telVelho = dados.get('telVelho')
    telNovo = dados.get('telNovo')

    if telNovo is None or telVelho is None:
        return jsonify(False)
    

    #Telefone
    planilha_completa_tel = client.open_by_key(os.getenv('ID_EMPRESA_TELEFONES'))
    planilha_tel = planilha_completa_tel.get_worksheet(0)
    dados_tel = planilha_tel.get_all_records()
    df_tel = pd.DataFrame(dados_tel)

    posicao = None

    for indice, row in df_tel.iterrows():
        if str(row['telefone']) == str(telVelho):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_tel.update_cell(row = posicao, col = 1, value = str(telNovo))
    
    return jsonify(True)



# ----------- Funcionários ---------------

@app.route('/funcionario/cadastro', methods=['POST'])
def funcionario_cadastro():
    dados = request.json
    email = dados.get('email')
    senha = dados.get('senha')

    if senha is None or email is None:
        return jsonify(False)
    

    #Cadastro
    planilha_completa_cadastro = client.open_by_key(os.getenv('ID_FUNCIONARIO_CADASTRO'))
    planilha_cadastro = planilha_completa_cadastro.get_worksheet(0)
    dados_cadastro = planilha_cadastro.get_all_records()
    df_cadastro = pd.DataFrame(dados_cadastro)
    tamanho = len(df_cadastro) + 2

    #Cadastro anom
    planilha_completa_cadastro_anom = client.open_by_key(os.getenv('ID_FUNCIONARIO_CADASTRO_ANOM'))
    planilha_cadastro_anom = planilha_completa_cadastro_anom.get_worksheet(0)
    
    hash_senha = ph.hash(senha)
    resp = 'Funcio_Email_' + str(tamanho).zfill(4)

    planilha_cadastro.update_cell(row = tamanho, col = 1, value = str(email))
    planilha_cadastro.update_cell(row = tamanho, col = 2, value = hash_senha)

    planilha_cadastro_anom.update_cell(row = tamanho, col = 1, value = resp)
    planilha_cadastro_anom.update_cell(row = tamanho, col = 2, value = hash_senha)
    

    return jsonify(hash_senha)



@app.route('/funcionario/login', methods=['POST'])
def funcionario_verificar():

    dados = request.json
    email = dados.get('email')
    senha = dados.get('senha')

    if senha is None or email is None:
        return jsonify(False)
    
    #cadastro
    planilha_completa_cadasto = client.open_by_key(os.getenv('ID_FUNCIONARIO_CADASTRO'))
    planilha_cadastro = planilha_completa_cadasto.get_worksheet(0)
    dados_cadastro = planilha_cadastro.get_all_records()
    df_cadastro = pd.DataFrame(dados_cadastro)
    
    posicao = None

    for indice, row in df_cadastro.iterrows():
        if row['email'] == str(email):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    if ph.verify(planilha_cadastro.cell(posicao, 2), str(senha)):
        return jsonify(True)
    else:
        return jsonify(False)   
    


@app.route('/funcionario/telefone', methods=['POST'])
def funcionario_telefone():
    dados = request.json
    telefone = dados.get('telefone')

    if telefone is None:
        return jsonify(False)

    #telefone
    planilha_completa_tel = client.open_by_key(os.getenv('ID_FUNCIONARIO_TELEFONES'))
    planilha_tel = planilha_completa_tel.get_worksheet(0)
    dados_tel = planilha_tel.get_all_records()
    df_tel = pd.DataFrame(dados_tel)
    tamanho = len(df_tel) + 2

    #telefone anom
    planilha_completa_tel_anom = client.open_by_key(os.getenv('ID_FUNCIONARIO_TELEFONES_ANOM'))
    planilha_tel_anom = planilha_completa_tel_anom.get_worksheet(0)


    resp = 'Funcio_Tel_' + str(tamanho).zfill(4)

    planilha_tel.update_cell(row = tamanho, col = 1, value = str(telefone))
    
    planilha_tel_anom.update_cell(row = tamanho, col = 1, value = resp)

    return jsonify(True)



#-----------------------Alterar-----------------------

@app.route('/funcionario/alterar-email', methods=['POST'])
def funcionario_alterar_email():
    dados = request.json
    emailVelho = dados.get('emailVelho')
    emailNovo = dados.get('emailNovo')

    if emailNovo is None or emailVelho is None:
        return jsonify(False)
    
    #Email
    planilha_completa_email = client.open_by_key(os.getenv('ID_FUNCIONARIO_EMAIL'))
    planilha_email = planilha_completa_email.get_worksheet(0)
    dados_email = planilha_email.get_all_records()
    df_email = pd.DataFrame(dados_email)
    
    posicao = None
    
    for indice, row in df_email.iterrows:
        if row['email'] == str(emailVelho):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_email.update_cell(row = posicao, col = 1, value = str(emailNovo))

    return jsonify(True)

@app.route('/funcionario/alterar-senha', methods=['POST'])
def funcionario_alterar_senha():
    dados = request.json
    senhaVelha = dados.get('senhaVelha')
    senhaNova = dados.get('senhaNova')

    if senhaNova is None or senhaVelha is None:
        return jsonify(False)
    
    #Senha
    planilha_completa_senha = client.open_by_key(os.getenv('ID_FUNCIONARIO_CADASTRO'))
    planilha_senha = planilha_completa_senha.get_worksheet(0)
    dados_senha = planilha_senha.get_all_records()
    df_senha = pd.DataFrame(dados_senha) 


    posicao = None

    for indice, row in df_senha.iterrows():
        if ph.verify(row['senha'], str(senhaVelha)):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_senha.update_cell(row = posicao, col = 2, value = ph.hash(senhaNova))

    return jsonify(ph.hash(senhaNova))


@app.route('/funcionario/telefone', methods=['POST'])
def funcionario_alterar_telefone():
    dados = request.json
    telVelho = dados.get('telVelho')
    telNovo = dados.get('telNovo')

    if telNovo is None or telVelho is None:
        return jsonify(False)
    

    #Telefone
    planilha_completa_tel = client.open_by_key(os.getenv('ID_FUNCIONARIO_TELEFONES'))
    planilha_tel = planilha_completa_tel.get_worksheet(0)
    dados_tel = planilha_tel.get_all_records()
    df_tel = pd.DataFrame(dados_tel)

    posicao = None

    for indice, row in df_tel.iterrows():
        if str(row['telefone']) == str(telVelho):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_tel.update_cell(row = posicao, col = 1, value = str(telNovo))
    
    return jsonify(True)

#------------------ Adiministrador ---------------------


@app.route('/admin/cadastro', methods=['POST'])
def admin_cadastro():
    dados = request.json
    email = dados.get('email')
    senha = dados.get('senha')

    if senha is None or email is None:
        return jsonify(False)
    
    #cadastro
    planilha_completa_cadastro = client.open_by_key(os.getenv('ID_ADIMIN_CADASTRO'))
    planilha_cadastro = planilha_completa_cadastro.get_worksheet(0)
    dados_cadastro = planilha_cadastro.get_all_records()
    df_cadastro = pd.DataFrame(dados_cadastro)
    tamanho = len(df_cadastro) + 2

    #cadastro anom
    planilha_completa_cadastro_anom = client.open_by_key(os.getenv('ID_ADIMIN_CADASTRO_ANOM'))
    planilha_cadastro_anom = planilha_completa_cadastro_anom.get_worksheet(0)
    
    hash_senha = ph.hash(senha)
    resp = 'Admin_Email_' + str(tamanho).zfill(4)


    planilha_cadastro.update_cell(row = tamanho, col = 1, value = str(email))
    planilha_cadastro.update_cell(row = tamanho, col = 2, value= hash_senha)

    planilha_cadastro_anom.update_cell(row = tamanho, col = 1, value = resp)
    planilha_cadastro_anom.update_cell(row = tamanho, col = 1, value = hash_senha)


    return jsonify(hash_senha)

@app.route('/admin/login', methods=['POST'])
def admin_verificar():
    dados = request.json
    email = dados.get('email')
    senha = dados.get('senha')

    if senha is None or email is None:
        return jsonify(False)
    
    #Email
    planilha_completa_email = client.open_by_key(os.getenv('ID_ADMIN_CADASTRO'))
    planilha_email = planilha_completa_email.get_worksheet(0)
    dados_email = planilha_email.get_all_records()
    df_email = pd.DataFrame(dados_email)


    posicao = None

    for indice, row in df_email.iterrows():
        if row['email'] == str(email):
            posicao = indice + 2
            break

    if posicao == None:
        return jsonify(False)

    if ph.verify(planilha_email.cell(posicao, 2).value, str(senha)):
        return jsonify(True)
    else:
        return jsonify(False)
    


#--------------------------------Alterar-------------------------------------

@app.route('/admin/alterar-email', methods=['POST'])
def admin_alterar_email():
    dados = request.json
    emailVelho = dados.get('emailVelho')
    emailNovo = dados.get('emailNovo')

    if emailNovo is None or emailVelho is None:
        return jsonify(False)
    
    #Email
    planilha_completa_email = client.open_by_key(os.getenv('ID_ADMIN_EMAIL'))
    planilha_email = planilha_completa_email.get_worksheet(0)
    dados_email = planilha_email.get_all_records()
    df_email = pd.DataFrame(dados_email)
    
    posicao = None
    
    for indice, row in df_email.iterrows:
        if row['email'] == str(emailVelho):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_email.update_cell(row = posicao, col = 1, value = str(emailNovo))

    return jsonify(True)


@app.route('/admin/alterar-senha', methods=['POST'])
def admin_alterar_senha():
    dados = request.json
    senhaVelha = dados.get('senhaVelha')
    senhaNova = dados.get('senhaNova')

    if senhaNova is None or senhaVelha is None:
        return jsonify(False)
    
    #Senha
    planilha_completa_senha = client.open_by_key(os.getenv('ID_ADMIN_CADASTRO'))
    planilha_senha = planilha_completa_senha.get_worksheet(0)
    dados_senha = planilha_senha.get_all_records()
    df_senha = pd.DataFrame(dados_senha) 


    posicao = None

    for indice, row in df_senha.iterrows():
        if ph.verify(row['senha'], str(senhaVelha)):
            posicao = indice + 2
            break

    if posicao is None:
        return jsonify(False)
    
    planilha_senha.update_cell(row = posicao, col = 2, value = ph.hash(senhaNova))

    return jsonify(ph.hash(senhaNova))


if __name__ == '__main__':
    app.run(debug=True)
