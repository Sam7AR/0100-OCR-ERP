import {
  IsDateString,
  IsNotEmpty,
  IsOptional,
  IsString,
} from 'class-validator';

export class CreateFacturaDto {
  @IsString()
  @IsNotEmpty()
  archivoOriginal: string;

  @IsOptional()
  @IsString()
  archivoPath?: string;

  @IsString()
  @IsNotEmpty()
  status: string;

  @IsOptional()
  @IsString()
  proveedor?: string;

  @IsOptional()
  @IsString()
  rif?: string;

  @IsOptional()
  @IsString()
  numeroFactura?: string;

  @IsOptional()
  @IsString()
  fecha?: string;

  @IsString()
  @IsNotEmpty()
  jsonData: string;

  @IsOptional()
  @IsDateString()
  createdAt?: string;
}
