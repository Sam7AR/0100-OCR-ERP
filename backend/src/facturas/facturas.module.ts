import { Module } from '@nestjs/common';
import { UploadsModule } from '../uploads/uploads.module';
import { FacturasController } from './facturas.controller';
import { FacturasService } from './facturas.service';

@Module({
  imports: [UploadsModule],
  controllers: [FacturasController],
  providers: [FacturasService],
})
export class FacturasModule {}
